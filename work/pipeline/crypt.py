"""대시보드 데이터 암호화/복호화 (비밀번호 기반, 브라우저 WebCrypto와 호환)
- 암호화: python3 crypt.py enc <data.json> <data.enc.json>
- 복호화: python3 crypt.py dec <data.enc.json> <data.json>
비밀번호는 환경변수 DASH_PW로만 받는다. 파일·로그·커밋에 비밀번호를 남기지 않는다.
방식: PBKDF2-SHA256(600,000회, 16바이트 salt) → AES-256-GCM(12바이트 IV)
"""
import base64, json, os, sys
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ITER = 600_000

def key(pw, salt, it=ITER):
    return PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=it).derive(pw.encode('utf-8'))

def pw():
    p = os.environ.get('DASH_PW', '')
    if not p:
        sys.exit('DASH_PW 환경변수가 없습니다')
    return p

def enc(src, dst):
    raw = open(src, 'rb').read()
    d = json.loads(raw)
    salt, iv = os.urandom(16), os.urandom(12)
    ct = AESGCM(key(pw(), salt)).encrypt(iv, raw, None)
    b = lambda x: base64.b64encode(x).decode()
    json.dump({'v': 1, 'kdf': 'PBKDF2-SHA256', 'iter': ITER, 'salt': b(salt), 'iv': b(iv), 'ct': b(ct),
               'generatedAt': d.get('generatedAt', '')}, open(dst, 'w'))
    print('encrypted', len(raw), 'bytes →', dst)

def dec(src, dst):
    e = json.load(open(src))
    u = base64.b64decode
    raw = AESGCM(key(pw(), u(e['salt']), e.get('iter', ITER))).decrypt(u(e['iv']), u(e['ct']), None)
    open(dst, 'wb').write(raw)
    print('decrypted →', dst)

if __name__ == '__main__':
    {'enc': enc, 'dec': dec}[sys.argv[1]](sys.argv[2], sys.argv[3])
