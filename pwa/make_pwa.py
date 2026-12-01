# Costruisce la versione web installabile (PWA) per iPhone, Android e browser:
# pagina del gioco, caratteri in locale, icone, manifest e service worker per l'uso offline.
# Uscita: ../docs (la cartella pubblicata da GitHub Pages).
import os, re, shutil, json, hashlib
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.join(ROOT, '..', 'index.html')
OUT = os.path.join(ROOT, '..', 'docs')
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)

s = open(GAME, encoding='utf-8').read()
# caratteri in locale, niente Google Fonts (serve per giocare offline)
s = re.sub(r'<link rel="preconnect" href="https://fonts\.(googleapis|gstatic)\.com"[^>]*>', '', s)
s = re.sub(r'<link href="https://fonts\.googleapis\.com/[^"]*" rel="stylesheet">', '<link rel="stylesheet" href="./fonts/fonts.css">', s)
assert 'fonts.googleapis' not in s and 'fonts.gstatic' not in s
s = s.replace('<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">',
              '<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">')
assert 'viewport-fit=cover' in s

head = '''<link rel="manifest" href="./manifest.webmanifest">
<meta name="theme-color" content="#2a6fe0">
<meta name="description" content="Gioco di lavanderia industriale: ritira, smista, lava, asciuga, stira, imbusta e consegna la biancheria di hotel e ristoranti.">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Lavanderia">
<link rel="apple-touch-icon" href="./icons/apple-touch-icon.png">
<link rel="icon" type="image/png" sizes="192x192" href="./icons/icon-192.png">
<style>#iosHint{position:fixed;left:max(12px,env(safe-area-inset-left,0px));right:max(12px,env(safe-area-inset-right,0px));bottom:calc(60px + env(safe-area-inset-bottom,0px));z-index:50;background:#fff;color:#14202c;border-radius:16px;padding:12px 46px 12px 14px;font:600 15px/1.4 'Baloo 2',system-ui,sans-serif;box-shadow:0 4px 0 rgba(0,0,0,.15),0 8px 24px rgba(0,0,0,.18)}#iosHint b{color:#2a6fe0}#iosHint button{position:absolute;top:6px;right:6px;width:36px;height:36px;border:0;border-radius:10px;background:#eef2f6;color:#14202c;font-size:20px}</style>
'''
tail = '''<div id="iosHint" hidden>Per installare il gioco: tocca <b>Condividi</b> (il quadrato con la freccia) e poi <b>Aggiungi alla schermata Home</b>.<button type="button" aria-label="Chiudi" id="iosHintX">×</button></div>
<script>
if('serviceWorker' in navigator)addEventListener('load',()=>navigator.serviceWorker.register('./sw.js').catch(()=>{}));
(function(){const ios=/iPad|iPhone|iPod/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
  const standalone=navigator.standalone||matchMedia('(display-mode: standalone)').matches||matchMedia('(display-mode: fullscreen)').matches;
  let seen=false;try{seen=localStorage.getItem('lav_ioshint')==='1'}catch(e){}
  if(ios&&!standalone&&!seen){const h=document.getElementById('iosHint');h.hidden=false;document.getElementById('iosHintX').onclick=()=>{h.hidden=true;try{localStorage.setItem('lav_ioshint','1')}catch(e){}}}})();
</script>
'''
assert s.count('</head>') == 1 and s.count('</body>') == 1
s = s.replace('</head>', head + '</head>').replace('</body>', tail + '</body>')
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(s)

shutil.copytree(os.path.join(ROOT, 'fonts'), os.path.join(OUT, 'fonts'))

# icona: una lavatrice con la biancheria colorata del gioco
def icon(S, scale, bg=True):
    K = 4; N = S * K
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if bg:
        for y in range(N):
            t = y / N
            c = tuple(int(a + (b - a) * t) for a, b in zip((88, 165, 255), (36, 104, 222)))
            d.line([(0, y), (N, y)], fill=c + (255,))
    w = N * scale; x0 = (N - w) / 2; y0 = (N - w * 1.08) / 2; h = w * 1.08
    sh = w * .045
    d.rounded_rectangle([x0 + sh, y0 + sh * 1.4, x0 + w + sh, y0 + h + sh * 1.4], radius=w * .14, fill=(10, 40, 100, 70))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=w * .14, fill=(244, 247, 251, 255))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h * .22], radius=w * .14, fill=(47, 74, 107, 255))
    d.rectangle([x0, y0 + h * .12, x0 + w, y0 + h * .22], fill=(47, 74, 107, 255))
    d.ellipse([x0 + w * .74, y0 + h * .07, x0 + w * .82, y0 + h * .07 + w * .08], fill=(59, 227, 122, 255))
    d.rounded_rectangle([x0 + w * .12, y0 + h * .085, x0 + w * .5, y0 + h * .135], radius=w * .02, fill=(255, 255, 255, 120))
    cx = x0 + w / 2; cy = y0 + h * .6; R1 = w * .34
    d.ellipse([cx - R1, cy - R1, cx + R1, cy + R1], fill=(185, 195, 207, 255))
    R2 = R1 * .8
    d.ellipse([cx - R2, cy - R2, cx + R2, cy + R2], fill=(43, 108, 196, 255))
    for (ox, oy, r, col) in [(-.32, .18, .42, (255, 162, 43)), (.3, .22, .4, (255, 83, 87)), (0, -.2, .45, (162, 117, 255)), (.05, .45, .3, (37, 192, 122))]:
        rr = R2 * r; px = cx + ox * R2; py = cy + oy * R2
        d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=col + (255,))
    d.arc([cx - R2 * .72, cy - R2 * .72, cx + R2 * .72, cy + R2 * .72], 200, 260, fill=(255, 255, 255, 170), width=int(w * .03))
    return im.resize((S, S), Image.LANCZOS)

os.makedirs(os.path.join(OUT, 'icons'))
icon(180, .62).convert('RGB').save(os.path.join(OUT, 'icons', 'apple-touch-icon.png'))
icon(192, .62).convert('RGB').save(os.path.join(OUT, 'icons', 'icon-192.png'))
icon(512, .62).convert('RGB').save(os.path.join(OUT, 'icons', 'icon-512.png'))
icon(512, .5).convert('RGB').save(os.path.join(OUT, 'icons', 'maskable-512.png'))

json.dump({"name": "Lavanderia Tycoon", "short_name": "Lavanderia",
           "description": "Gioco di lavanderia industriale: dalla biancheria sporca di hotel e ristoranti alla consegna.",
           "lang": "it", "start_url": "./index.html", "scope": "./", "display": "fullscreen",
           "display_override": ["fullscreen", "standalone"], "orientation": "portrait",
           "background_color": "#a3d47c", "theme_color": "#2a6fe0",
           "icons": [{"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
                     {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
                     {"src": "icons/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]},
          open(os.path.join(OUT, 'manifest.webmanifest'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# service worker: tutto in cache alla prima visita, poi funziona offline; la versione cambia con i contenuti
files = []; h = hashlib.sha256()
for dp, _, fs in os.walk(OUT):
    for f in sorted(fs):
        p = os.path.relpath(os.path.join(dp, f), OUT).replace(os.sep, '/')
        files.append('./' + p); h.update(p.encode()); h.update(open(os.path.join(dp, f), 'rb').read())
files.sort(); ver = 'lavanderia-' + h.hexdigest()[:12]
sw = '''const V=%s,CORE=%s.concat(['./']);
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==V).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);if(u.origin!==location.origin)return;
  e.respondWith(caches.match(r,{ignoreSearch:true}).then(hit=>hit||fetch(r).then(res=>{if(res.ok){const cp=res.clone();caches.open(V).then(c=>c.put(r,cp))}return res}).catch(()=>r.mode==='navigate'?caches.match('./index.html'):Response.error())))});
''' % (json.dumps(ver), json.dumps(files))
open(os.path.join(OUT, 'sw.js'), 'w').write(sw)
open(os.path.join(OUT, '.nojekyll'), 'w').write('')
print('ok', ver, len(files), 'file')
