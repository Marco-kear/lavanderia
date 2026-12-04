/* Lavanderia Tycoon: verifica dei pagamenti Stripe e salvataggio online (Cloudflare Worker).
   Impostazioni del Worker:
   - variabile segreta STRIPE_KEY: chiave limitata di Stripe con permesso di sola lettura su "Checkout Sessions"
   - spazio KV collegato col nome LAV
   Percorsi: /verify?sid=cs_...   /save (POST {code,data})   /load?code=...   */
const PACKS = { 99: '50k', 199: '200k', 399: '500k', 999: '5m' }; // prezzo in centesimi → pacchetto
const ORIGINS = ['https://marco-kear.github.io', 'https://appassets.balistica'];
function cors(req) {
  const o = req.headers.get('Origin') || '';
  const ok = ORIGINS.includes(o) || /\.(claude\.ai|claudeusercontent\.com)$/.test(new URL(o || 'https://x.invalid').hostname);
  return { 'Access-Control-Allow-Origin': ok ? o : ORIGINS[0], 'Access-Control-Allow-Methods': 'GET,POST,OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type', 'Vary': 'Origin' };
}
const json = (req, o, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'Content-Type': 'application/json', ...cors(req) } });
export default {
  async fetch(req, env) {
    const u = new URL(req.url);
    if (req.method === 'OPTIONS') return new Response(null, { headers: cors(req) });
    /* pagamento: Stripe dice se la sessione è pagata e quanto; ogni sessione vale una volta sola, su qualsiasi telefono */
    if (u.pathname === '/verify') {
      const sid = u.searchParams.get('sid') || '';
      if (!/^cs_(live|test)_[A-Za-z0-9]{10,200}$/.test(sid)) return json(req, { ok: false, why: 'codice di pagamento non valido' }, 400);
      if (await env.LAV.get('paid:' + sid)) return json(req, { ok: false, used: true, why: 'questo pagamento è già stato accreditato' });
      const r = await fetch('https://api.stripe.com/v1/checkout/sessions/' + encodeURIComponent(sid), { headers: { Authorization: 'Bearer ' + env.STRIPE_KEY } });
      if (!r.ok) return json(req, { ok: false, why: 'pagamento non trovato' }, 404);
      const s = await r.json();
      if (s.payment_status !== 'paid') return json(req, { ok: false, why: 'pagamento non completato' });
      const pk = PACKS[s.amount_subtotal] || PACKS[s.amount_total];
      if (!pk) return json(req, { ok: false, why: 'pacchetto sconosciuto' });
      await env.LAV.put('paid:' + sid, JSON.stringify({ pk, t: Date.now() }));
      return json(req, { ok: true, pk });
    }
    /* salvataggio online: chi ha il codice può caricare e aggiornare la partita */
    if (u.pathname === '/save' && req.method === 'POST') {
      const b = await req.json().catch(() => null);
      if (!b || !/^[A-Z0-9]{12}$/.test(b.code || '') || typeof b.data !== 'string' || b.data.length > 600000) return json(req, { ok: false, why: 'dati non validi' }, 400);
      const t = Date.now();
      await env.LAV.put('save:' + b.code, JSON.stringify({ data: b.data, t }));
      return json(req, { ok: true, t });
    }
    if (u.pathname === '/load') {
      const c = (u.searchParams.get('code') || '').toUpperCase().replace(/[^A-Z0-9]/g, '');
      const v = await env.LAV.get('save:' + c);
      if (!v) return json(req, { ok: false, why: 'codice non trovato' }, 404);
      return json(req, { ok: true, ...JSON.parse(v) });
    }
    return json(req, { ok: true, name: 'lavanderia' });
  }
};
