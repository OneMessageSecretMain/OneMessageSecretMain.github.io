#!/usr/bin/env python3
"""Prüft, ob index.html wirklich vom Entwickler unterschrieben ist.

Aufruf:  python3 signatur_pruefen.py index.html index.sig sw.js
Die öffentlichen Schlüssel stehen in sw.js (const KEYS=[...]). Geprüft wird genau das,
was auch der Service Worker auf jedem Handy prüft:
  1. SHA-256 von index.html = Feld h in index.sig
  2. ECDSA-P-256-Unterschrift über "onemessage-release|<Build>|<h>" mit einem Schlüssel aus sw.js
  3. Build-Nummer in index.sig = data-build in index.html
Braucht: pip install cryptography
"""
import base64, hashlib, json, re, sys
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature
from cryptography.exceptions import InvalidSignature

def b64(s): return base64.urlsafe_b64decode(s.replace("+", "-").replace("/", "_") + "=" * (-len(s) % 4))
html_pfad, sig_pfad, sw_pfad = (sys.argv[1:4] + ["index.html", "index.sig", "sw.js"][len(sys.argv) - 1:])[:3]
body = open(html_pfad, "rb").read(); sig = json.load(open(sig_pfad)); sw = open(sw_pfad, encoding="utf-8").read()
m = re.search(r"const KEYS=(\[.*?\]);", sw, re.S)
keys = json.loads(m.group(1)) if m else []
h = hashlib.sha256(body).hexdigest()
build = int(re.search(rb'data-build="(\d+)"', body).group(1))
print("SHA-256 von index.html:", h)
print("Build in index.html:   ", build)
ok_h = sig.get("h") == h; print("1. Prüfsumme passt zu index.sig:", "ja" if ok_h else "NEIN")
gueltig = None
for k in keys:
    x, y = int.from_bytes(b64(k["x"]), "big"), int.from_bytes(b64(k["y"]), "big")
    pub = ec.EllipticCurvePublicNumbers(x, y, ec.SECP256R1()).public_key()
    raw = b64(sig["s"]); der = encode_dss_signature(int.from_bytes(raw[:32], "big"), int.from_bytes(raw[32:], "big"))
    try:
        pub.verify(der, ("onemessage-release|%d|%s" % (sig["v"], sig["h"])).encode(), ec.ECDSA(hashes.SHA256())); gueltig = k.get("kid", "?"); break
    except InvalidSignature: pass
print("2. Unterschrift gültig:", ("ja, Schlüssel " + gueltig) if gueltig else "NEIN", f"({len(keys)} Schlüssel in sw.js)")
ok_v = sig.get("v") == build; print("3. Build-Nummer passt:", "ja" if ok_v else "NEIN")
alles = ok_h and gueltig and ok_v
print("\nErgebnis:", "ECHT – diese Datei hat der Entwickler unterschrieben." if alles else "NICHT BESTÄTIGT")
sys.exit(0 if alles else 1)
