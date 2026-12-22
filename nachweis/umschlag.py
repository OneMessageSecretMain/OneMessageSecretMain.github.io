"""onemessagesecret: Umschlag App <-> Server B in Python (für die Prüfungen).
Unabhängig von der App gebaut: HPKE kommt aus pyhpke, der Rest aus cryptography.
Gleiches Format wie hpke.js in der App und gateway.ts auf Server B."""
import base64, json, os, struct
from pyhpke import CipherSuite, KEMId, KDFId, AEADId, KEMKey
from cryptography.hazmat.primitives import hmac, hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

CS = CipherSuite.new(KEMId.DHKEM_X25519_HKDF_SHA256, KDFId.HKDF_SHA256, AEADId.AES128_GCM)
LREQ, LRES = b"onemessagesecret request", b"onemessagesecret response"

def _hmac(k, d):
    h = hmac.HMAC(k, hashes.SHA256()); h.update(d); return h.finalize()
def _expand(prk, info, n):
    t, o, i = b"", b"", 1
    while len(o) < n: t = _hmac(prk, t + info + bytes([i])); o += t; i += 1
    return o[:n]
def pad(b):
    L = len(b) + 4; n = 1024
    while n < L and n < 262144: n *= 4
    if n < L: n = -(-L // 262144) * 262144
    return struct.pack(">I", len(b)) + b + bytes(n - L)
def unpad(o):
    n = struct.unpack(">I", o[:4])[0]
    if n > len(o) - 4: raise ValueError("Polster ungültig")
    return o[4:4 + n]
def hdr(kid): return bytes([kid, 0, 0x20, 0, 1, 0, 1])
def _resp_keys(ctx, enc, rn):
    prk = _hmac(enc + rn, ctx.export(LRES, 16))
    return _expand(prk, b"key", 16), _expand(prk, b"nonce", 12)
def _u(s): return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))

def schliessen(pub, obj):
    """Wie die App: Anfrage verschließen. pub = {"kid":..,"x":..}. Gibt (bytes, antwort_oeffnen) zurück."""
    pk = KEMKey.from_jwk({"kty": "OKP", "crv": "X25519", "x": pub["x"]})
    h = hdr(pub["kid"]); enc, ctx = CS.create_sender_context(pk, info=LREQ + b"\0" + h)
    req = h + enc + ctx.seal(pad(json.dumps(obj).encode()))
    def oeffnen(resp):
        k, n = _resp_keys(ctx, enc, resp[:16])
        return json.loads(unpad(AESGCM(k).decrypt(n, resp[16:], None)))
    return req, oeffnen

def oeffnen(priv, req):
    """Wie Server B: Anfrage öffnen. Gibt (inhalt, antwort_schliessen) zurück."""
    if req[:7] != hdr(priv["kid"]): raise ValueError("Falscher Schlüssel")
    enc = req[7:39]
    sk = KEMKey.from_jwk({"kty": "OKP", "crv": "X25519", "d": priv["d"], "x": priv["x"]})
    ctx = CS.create_recipient_context(enc, sk, info=LREQ + b"\0" + req[:7])
    obj = json.loads(unpad(ctx.open(req[39:])))
    def antwort(s, b):
        rn = os.urandom(16); k, n = _resp_keys(ctx, enc, rn)
        return rn + AESGCM(k).encrypt(n, pad(json.dumps({"s": s, "b": b}).encode()), None)
    return obj, antwort
