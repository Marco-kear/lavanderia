# Costruisce l'APK firmato di Lavanderia Tycoon senza Android SDK.
#
#   python3 android/build_apk.py <chiave.p12> <password> [versionCode] [versionName]
#
# Riusa il contenitore Android di Balistica 155 (android/base: una WebView a schermo intero che
# carica il gioco dagli asset, sorgente in base/MainActivity.java) e ci mette dentro Lavanderia:
#   - manifest binario: nuovo nome pacchetto, nome dell'app, versione
#   - risorse: colore di sfondo dell'icona adattiva; icone PNG ridisegnate
#   - assets/www: index.html (bootstrap.html) apre il gioco dal sito, che così si aggiorna da solo;
#     game.html è il gioco con i caratteri inclusi, usato se alla prima apertura manca la rete
# Poi allinea i file non compressi e firma con lo schema APK v2 (Android 7+).
# Uscita: docs/android/Lavanderia.apk e docs/android/index.html (pagina di download).
import os, re, sys, io, struct, zipfile, hashlib, shutil
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.serialization import pkcs12

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(ROOT, '..')
sys.path.insert(0, os.path.join(REPO, 'pwa'))
from icona import icon, rounded

PACKAGE = 'com.marcokear.lavanderia'
LABEL = 'Lavanderia'
BG = 0xff3a86f0  # sfondo dell'icona adattiva
OLD_PACKAGE, OLD_LABEL, OLD_ACTIVITY = 'com.balistica.gioco', 'Balistica 155', '.MainActivity'
ACTIVITY = 'com.balistica.gioco.MainActivity'  # la classe nel classes.dex del contenitore
OLD_BG = 0xff1f2a18

# ---------- manifest binario (AXML) ----------
def read_pool(b, off):
    typ, hsz, size, sc, stc, flags, sstart, ststart = struct.unpack_from('<HHIIIIII', b, off)
    assert typ == 1 and stc == 0
    offs = struct.unpack_from('<%dI' % sc, b, off + hsz)
    utf8 = bool(flags & 0x100); out = []
    for o in offs:
        p = off + sstart + o
        if utf8:
            n = b[p]; p += 2 if n & 0x80 else 1
            m = b[p]; p += 1
            if m & 0x80: m = ((m & 0x7f) << 8) | b[p]; p += 1
            out.append(b[p:p + m].decode('utf-8'))
        else:
            n = struct.unpack_from('<H', b, p)[0]; p += 2
            if n & 0x8000: n = ((n & 0x7fff) << 16) | struct.unpack_from('<H', b, p)[0]; p += 2
            out.append(b[p:p + 2 * n].decode('utf-16-le'))
    return out, flags, size

def build_pool(strings, flags):
    utf8 = bool(flags & 0x100); data = b''; offs = []
    ln = lambda x: bytes([x]) if x < 0x80 else bytes([0x80 | (x >> 8), x & 0xff])
    for s in strings:
        offs.append(len(data))
        if utf8:
            e = s.encode('utf-8'); data += ln(len(s.encode('utf-16-le')) // 2) + ln(len(e)) + e + b'\0'
        else:
            e = s.encode('utf-16-le'); data += struct.pack('<H', len(e) // 2) + e + b'\0\0'
    data += b'\0' * (-len(data) % 4)
    start = 28 + 4 * len(strings)
    return struct.pack('<HHIIIIII', 1, 28, start + len(data), len(strings), 0, flags, start, 0) + struct.pack('<%dI' % len(strings), *offs) + data

def patch_manifest(b, vcode, vname):
    strings, flags, psize = read_pool(b, 8)
    repl = {OLD_PACKAGE: PACKAGE, OLD_LABEL: LABEL, OLD_ACTIVITY: ACTIVITY, '1.0': vname}
    for k in (OLD_PACKAGE, OLD_LABEL, OLD_ACTIVITY): assert strings.count(k) == 1, k
    strings = [repl.get(s, s) for s in strings]
    rest = bytearray(b[8 + psize:])
    # versionCode: attributo intero del tag <manifest> (il primo START_TAG)
    p = 0
    while p < len(rest):
        typ, hsz, size = struct.unpack_from('<HHI', rest, p)
        if typ == 0x0102:
            ast, asz, acnt = struct.unpack_from('<HHH', rest, p + 16 + 8)
            for i in range(acnt):
                a = p + 16 + ast + i * asz
                if strings[struct.unpack_from('<I', rest, a + 4)[0]] == 'versionCode':
                    assert rest[a + 15] == 0x10  # TYPE_INT_DEC
                    struct.pack_into('<I', rest, a + 16, vcode)
            break
        p += size
    pool = build_pool(strings, flags)
    body = pool + bytes(rest)
    return struct.pack('<HHI', 3, 8, 8 + len(body)) + body

# ---------- firma APK v2 ----------
def lp(x): return struct.pack('<I', len(x)) + x

def sign_v2(apk, key, cert):
    e = apk.rfind(b'PK\x05\x06'); assert e > 0
    cd_size, cd_off = struct.unpack_from('<II', apk, e + 12)
    contents, cd, eocd = apk[:cd_off], apk[cd_off:e], apk[e:]
    assert cd_off + cd_size == e
    def chunked(sections):
        ds = []
        for s in sections:
            for i in range(0, len(s), 1 << 20):
                c = s[i:i + (1 << 20)]; ds.append(hashlib.sha256(b'\xa5' + struct.pack('<I', len(c)) + c).digest())
        return hashlib.sha256(b'\x5a' + struct.pack('<I', len(ds)) + b''.join(ds)).digest()
    eocd_d = eocd[:16] + struct.pack('<I', cd_off) + eocd[20:]
    ALG = 0x0103  # RSASSA-PKCS1-v1_5 con SHA2-256
    digest = chunked([contents, cd, eocd_d])
    cert_der = cert.public_bytes(serialization.Encoding.DER)
    spki = key.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    signed = lp(lp(struct.pack('<I', ALG) + lp(digest))) + lp(lp(cert_der)) + lp(b'')
    sig = key.sign(signed, padding.PKCS1v15(), hashes.SHA256())
    signer = lp(signed) + lp(lp(struct.pack('<I', ALG) + lp(sig))) + lp(spki)
    value = lp(lp(signer))
    pair = struct.pack('<Q', 4 + len(value)) + struct.pack('<I', 0x7109871a) + value
    size = len(pair) + 8 + 16
    block = struct.pack('<Q', size) + pair + struct.pack('<Q', size) + b'APK Sig Block 42'
    return contents + block + cd + eocd[:16] + struct.pack('<I', cd_off + len(block)) + eocd[20:]

# ---------- file del gioco ----------
def www():
    s = open(os.path.join(REPO, 'index.html'), encoding='utf-8').read()
    s = re.sub(r'<link rel="preconnect" href="https://fonts\.(googleapis|gstatic)\.com"[^>]*>', '', s)
    s = re.sub(r'<link href="https://fonts\.googleapis\.com/[^"]*" rel="stylesheet">', '<link rel="stylesheet" href="./fonts/fonts.css">', s)
    s = s.replace('user-scalable=no">', 'user-scalable=no,viewport-fit=cover">', 1)
    assert 'fonts.googleapis' not in s and 'viewport-fit=cover' in s
    # index.html: avvio che apre il gioco dal sito (si aggiorna da solo); game.html: copia inclusa per giocare senza rete
    files = {'assets/www/index.html': open(os.path.join(ROOT, 'bootstrap.html'), 'rb').read(), 'assets/www/game.html': s.encode('utf-8')}
    fd = os.path.join(REPO, 'pwa', 'fonts')
    for f in sorted(os.listdir(fd)): files['assets/www/fonts/' + f] = open(os.path.join(fd, f), 'rb').read()
    return files

def png(im):
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True); return b.getvalue()

def main():
    key_path, pw = sys.argv[1], sys.argv[2]
    vcode = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    vname = sys.argv[4] if len(sys.argv) > 4 else '1.0'
    key, cert, _ = pkcs12.load_key_and_certificates(open(key_path, 'rb').read(), pw.encode())
    B = os.path.join(ROOT, 'base')
    entries = [('AndroidManifest.xml', patch_manifest(open(os.path.join(B, 'AndroidManifest.xml'), 'rb').read(), vcode, vname), True)]
    dens = [('mdpi', 48), ('hdpi', 72), ('xhdpi', 96), ('xxhdpi', 144), ('xxxhdpi', 192)]
    for d, s in dens:
        entries.append((f'res/mipmap-{d}/ic_launcher.png', png(rounded(icon(s, .62), s // 6)), False))
        entries.append((f'res/mipmap-{d}/ic_launcher_fg.png', png(icon(s * 9 // 4, .42, bg=False)), False))
    entries.append(('res/mipmap-anydpi-v26/ic_launcher.xml', open(os.path.join(B, 'ic_launcher_adaptive.xml'), 'rb').read(), True))
    arsc = open(os.path.join(B, 'resources.arsc'), 'rb').read()
    old = struct.pack('<HBBI', 8, 0, 0x1d, OLD_BG); assert arsc.count(old) == 1
    entries.append(('resources.arsc', arsc.replace(old, struct.pack('<HBBI', 8, 0, 0x1d, BG)), False))
    for n, data in www().items(): entries.append((n, data, not n.endswith('.woff2')))
    entries.append(('classes.dex', open(os.path.join(B, 'classes.dex'), 'rb').read(), True))
    # zip con i file non compressi allineati a 4 byte (come zipalign: Android 11+ lo richiede per resources.arsc)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as z:
        for name, data, deflate in entries:
            zi = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0)); zi.external_attr = 0o644 << 16
            zi.compress_type = zipfile.ZIP_DEFLATED if deflate else zipfile.ZIP_STORED
            if not deflate:
                off = buf.tell() + 30 + len(name.encode()); pad = (-(off + 6)) % 4
                zi.extra = struct.pack('<HHH', 0xD935, 2 + pad, 4) + b'\0' * pad
            z.writestr(zi, data)
    apk = buf.getvalue()
    for i in zipfile.ZipFile(io.BytesIO(apk)).infolist():
        if i.compress_type == zipfile.ZIP_STORED:
            nl, el = struct.unpack_from('<HH', apk, i.header_offset + 26); assert (i.header_offset + 30 + nl + el) % 4 == 0, i.filename
    apk = sign_v2(apk, key, cert)
    out = os.path.join(REPO, 'docs', 'android'); os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'Lavanderia.apk'), 'wb').write(apk)
    mb = f'{len(apk) / 1048576:.1f}'.replace('.', ',')
    tpl = open(os.path.join(ROOT, 'install_page.html'), encoding='utf-8').read()
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(tpl.replace('{{SIZE}}', mb).replace('{{VERSION}}', vname))
    print('APK', len(apk), 'byte, versione', vname, '(' + str(vcode) + ')', 'sha256', hashlib.sha256(apk).hexdigest()[:16])

if __name__ == '__main__':
    main()
