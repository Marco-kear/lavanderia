# Crea la chiave di firma dell'app (una volta sola): python3 android/make_key.py <file.p12> <password>
# Conservala fuori dal repository: per aggiornare l'app installata serve sempre la stessa chiave.
import sys, datetime
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import pkcs12

path, pw = sys.argv[1], sys.argv[2]
key = rsa.generate_private_key(public_exponent=65537, key_size=3072)
name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, 'Lavanderia Tycoon'), x509.NameAttribute(NameOID.ORGANIZATION_NAME, 'Marco-kear')])
now = datetime.datetime(2026, 12, 1, tzinfo=datetime.timezone.utc)
cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
        .serial_number(x509.random_serial_number()).not_valid_before(now).not_valid_after(now + datetime.timedelta(days=365 * 30))
        .sign(key, hashes.SHA256()))
open(path, 'wb').write(pkcs12.serialize_key_and_certificates(b'lavanderia', key, cert, None, serialization.BestAvailableEncryption(pw.encode())))
print('chiave creata:', path)
