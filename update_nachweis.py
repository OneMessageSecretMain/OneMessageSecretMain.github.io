#!/usr/bin/env python3
"""onemessagesecret: Nachweis für den Update-Schutz (sw.js).

Erzeugt eigene Test-Schlüssel, setzt sie in eine Kopie von sw.js ein (genau wie signieren.html)
und spielt Angriffe durch: veränderte App, fremder Schlüssel, fehlende Unterschrift, ältere Version.
Aufruf:  python3 update_nachweis.py [Ordner mit index.html und sw.js]
Braucht: playwright, cryptography (pip install cryptography).
"""
import base64, functools, hashlib, http.server, json, os, re, shutil, sys, tempfile, threading
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
from playwright.sync_api import sync_playwright

HIER = os.path.dirname(os.path.abspath(__file__))
APP = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HIER, ".."))
ERG = []
HINWEISE = []
def pruef(nr, aussage, ok, info=""):
    ERG.append((nr, aussage, bool(ok), info)); print(("BESTANDEN" if ok else "FEHLER   "), nr, aussage, ("  [" + info + "]") if info and not ok else "", flush=True)

b64u = lambda b: base64.urlsafe_b64encode(b).decode().rstrip("=")
def schluessel():
    k = ec.generate_private_key(ec.SECP256R1()); n = k.public_key().public_numbers()
    x, y = n.x.to_bytes(32, "big"), n.y.to_bytes(32, "big")
    return k, {"kid": hashlib.sha256(x + y).hexdigest()[:12], "x": b64u(x), "y": b64u(y)}
def unterschreiben(k, body, v):
    h = hashlib.sha256(body).hexdigest()
    r, s = decode_dss_signature(k.sign(("onemessage-release|%d|%s" % (v, h)).encode(), ec.ECDSA(hashes.SHA256())))
    return json.dumps({"v": v, "h": h, "s": b64u(r.to_bytes(32, "big") + s.to_bytes(32, "big"))})

haupt, haupt_pub = schluessel(); fremd, _ = schluessel()
html = open(os.path.join(APP, "index.html"), "rb").read()
build = int(re.search(rb'data-build="(\d+)"', html).group(1))
def version(n): return html.replace(b'data-build="%d"' % build, b'data-build="%d"' % n)
boese = html.replace(b"</body>", b"<p id=evil>BOESE</p></body>")

WEB = tempfile.mkdtemp(); SITE = os.path.join(WEB, "app"); os.makedirs(SITE)
sw = open(os.path.join(APP, "sw.js"), encoding="utf-8").read()
sw = re.sub(r"const KEYS=\[.*?\];", "const KEYS=" + json.dumps([haupt_pub]) + ";", sw, count=1, flags=re.S)
open(os.path.join(SITE, "sw.js"), "w", encoding="utf-8").write(sw)
# Die App kennt die erlaubten sw.js-Prüfsummen (SW_OK). In den Testversionen steht die Test-sw.js.
SW_HASH = hashlib.sha256(sw.encode("utf-8")).hexdigest()
html = re.sub(rb'const SW_OK=\[[^\]]*\];', b'const SW_OK=["' + SW_HASH.encode() + b'"];', html, count=1)
# Die App erlaubt nur Skripte mit bekannter Prüfsumme (CSP). Nach der Änderung oben neu berechnen.
def csp_neu(h):
    bl = re.findall(rb"<script>(.*?)</script>", h, re.S)
    hs = b" ".join(b"'sha256-" + base64.b64encode(hashlib.sha256(x).digest()) + b"'" for x in bl)
    return re.sub(rb"script-src [^;]*'wasm-unsafe-eval';", b"script-src " + hs + b" 'wasm-unsafe-eval';", h, count=1)
if b"'unsafe-inline' 'wasm-unsafe-eval'" not in html: html = csp_neu(html)
SERVER = re.search(rb'const URL_BASE="(https://[^"]+)/rest/v1/"', html).group(1).decode()
boese = html.replace(b"</body>", b"<p id=evil>BOESE</p></body>")
for f in ("manifest.json",):
    if os.path.exists(os.path.join(APP, f)): shutil.copy(os.path.join(APP, f), SITE)
def ausliefern(body, sig):
    open(os.path.join(SITE, "index.html"), "wb").write(body)
    p = os.path.join(SITE, "index.sig")
    if sig is None:
        if os.path.exists(p): os.remove(p)
    else: open(p, "w").write(sig)

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self): self.send_header("Cache-Control", "no-store"); super().end_headers()
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 8798), functools.partial(H, directory=WEB))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = "http://localhost:8798/app/"

with sync_playwright() as pw:
    b = pw.chromium.launch(**({"executable_path": os.environ["OM_CHROME"]} if os.environ.get("OM_CHROME") else {})); ctx = b.new_context(); ctx.add_init_script("window.OM_SWGUARD=true"); ctx.route(SERVER + "/**", lambda r: r.fulfill(status=200, body="null"))
    P = ctx.new_page()
    def build_jetzt(): return int(P.evaluate("document.getElementById('version').dataset.build"))
    def boese_drin(): return P.evaluate("!!document.getElementById('evil')")
    def leiste():
        P.wait_for_timeout(2500); return P.evaluate("$('updbar').hidden?'':$('updtext').textContent")
    def neu(): P.reload(); P.wait_for_timeout(1000)

    ausliefern(version(build), unterschreiben(haupt, version(build), build))
    P.goto(URL); P.wait_for_function("navigator.serviceWorker.controller", timeout=20000); neu()
    pruef("U1", "Richtig unterschriebene Version wird geladen", build_jetzt() == build and not boese_drin())

    ausliefern(boese, unterschreiben(haupt, version(build), build)); neu()
    l = leiste()
    pruef("U2", "Veränderte App mit alter Unterschrift: wird NICHT ausgeführt, Warnung erscheint", not boese_drin() and "blockiert" in l.lower(), l)

    ausliefern(boese, unterschreiben(fremd, boese, build + 5)); neu()
    l = leiste()
    pruef("U3", "Mit fremdem Schlüssel unterschrieben: wird NICHT ausgeführt", not boese_drin() and "blockiert" in l.lower(), l)

    ausliefern(boese, None); neu()
    l = leiste()
    pruef("U4", "Ganz ohne Unterschrift: wird NICHT ausgeführt", not boese_drin() and "blockiert" in l.lower(), l)

    ausliefern(version(build + 1), unterschreiben(haupt, version(build + 1), build + 1)); neu()
    l = leiste()
    try: P.click("#updgo", timeout=5000); P.wait_for_load_state(); P.wait_for_timeout(1500)
    except Exception: pass
    pruef("U5", "Echtes Update (neuere Nummer, richtig unterschrieben) wird angeboten und übernommen", build_jetzt() == build + 1, l)

    ausliefern(version(build), unterschreiben(haupt, version(build), build)); neu()
    l = leiste(); neu()
    pruef("U6", "Ältere, gültig unterschriebene Version wird abgelehnt (kein Zurückdrehen)", build_jetzt() == build + 1, l)

    # --- Neu (Fix 15.12.2026): auch ohne gespeicherte Version nie ungeprüft anzeigen ---
    def gesperrt(Q): return Q.evaluate("!!document.getElementById('omstop')")
    ausliefern(boese, None)
    C2 = b.new_context(); C2.route(SERVER + "/**", lambda r: r.fulfill(status=200, body="null"))
    Q = C2.new_page(); Q.goto(URL); Q.wait_for_function("navigator.serviceWorker.controller", timeout=20000)
    Q.reload(); Q.wait_for_timeout(1500)
    pruef("U7", "Neues Handy, Server liefert App ohne Unterschrift: ab dem Schutz wird sie NICHT ausgeführt, Sperrseite", gesperrt(Q) and not Q.evaluate("!!document.getElementById('evil')"))
    ausliefern(version(build + 1), unterschreiben(haupt, version(build + 1), build + 1)); Q.reload(); Q.wait_for_timeout(1500)
    pruef("U8", "Danach wieder richtig unterschrieben: App startet normal", not gesperrt(Q) and int(Q.evaluate("document.getElementById('version').dataset.build")) == build + 1)
    Q.evaluate("caches.delete('om-trust')"); ausliefern(boese, unterschreiben(haupt, version(build + 1), build + 1)); Q.reload(); Q.wait_for_timeout(1500)
    pruef("U9", "Gespeicherte Version gelöscht, veränderte App mit alter Unterschrift: NICHT ausgeführt, Sperrseite", gesperrt(Q) and not Q.evaluate("!!document.getElementById('evil')"))
    C2.close()

    # --- Neu (16.12.2026): Nebenseiten und Zwischenspeicher ---
    GIFT = """(async()=>{const b=await (await fetch('boese.txt')).arrayBuffer();
      const h=[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(x=>x.toString(16).padStart(2,'0')).join('');
      const c=await caches.open('om-trust'),alt=await (await c.match('meta')).json().catch(()=>({}));
      await c.put('app',new Response(b,{headers:{'content-type':'text/html; charset=utf-8'}}));
      await c.put('meta',new Response(JSON.stringify({...alt,h,at:Date.now()})));document.title='fertig'})()"""
    ausliefern(version(build + 1), unterschreiben(haupt, version(build + 1), build + 1))
    open(os.path.join(SITE, "boese.txt"), "wb").write(boese)
    open(os.path.join(SITE, "datenschutz.html"), "w", encoding="utf-8").write("<!doctype html><title>Datenschutz</title><p id=text>Text</p><script>" + GIFT + "</script>")
    C3 = b.new_context(); C3.add_init_script("window.OM_SWGUARD=true"); C3.route(SERVER + "/**", lambda r: r.fulfill(status=200, body="null"))
    R = C3.new_page(); R.goto(URL); R.wait_for_function("navigator.serviceWorker.controller", timeout=20000); R.reload(); R.wait_for_timeout(1500)
    R.goto(URL + "datenschutz.html"); R.wait_for_timeout(2500); titel = R.title(); lesbar = R.locator("#text").count() == 1
    R.goto(URL); R.wait_for_timeout(2000)
    pruef("U11", "Veränderte Nebenseite (Datenschutz) kann die App nicht austauschen: Text sichtbar, aber Skripte laufen dort nicht",
          lesbar and titel == "Datenschutz" and not R.evaluate("!!document.getElementById('evil')"))
    R.evaluate(GIFT); R.wait_for_timeout(800); R.goto(URL); R.wait_for_timeout(2000)
    pruef("U12", "Wird der Zwischenspeicher direkt verändert, fällt das beim Start auf: geprüfte App statt veränderter",
          not R.evaluate("!!document.getElementById('evil')") and int(R.evaluate("document.getElementById('version').dataset.build")) == build + 1)
    R.evaluate("(async()=>{const c=await caches.open('om-trust'),m=await (await c.match('meta')).json();delete m.sig;await c.put('meta',new Response(JSON.stringify(m)))})()")
    R.goto(URL); R.wait_for_timeout(2000)
    pruef("U13", "Umstieg von der alten sw.js (gespeicherte App noch ohne Unterschrift): wird neu geholt und geprüft, App startet normal",
          int(R.evaluate("document.getElementById('version').dataset.build")) == build + 1
          and R.evaluate("caches.open('om-trust').then(c=>c.match('meta')).then(r=>r.json()).then(m=>!!m.sig)"))
    C3.close()

    # Grenze (keine Prüfung): Wer auch sw.js austauschen kann (GitHub-Konto), schaltet den Schutz ab.
    sw_echt = open(os.path.join(SITE, "sw.js"), encoding="utf-8").read()
    open(os.path.join(SITE, "sw.js"), "w", encoding="utf-8").write(re.sub(r"const KEYS=\[.*?\];", "const KEYS=[];", sw_echt, count=1, flags=re.S))
    ausliefern(boese, None)
    ab = None; gewarnt = False
    for i in range(1, 5):
        P.reload(); P.wait_for_timeout(2500)
        if not boese_drin() and P.evaluate("!!document.getElementById('swalarm')&&!document.getElementById('swalarm').hidden"): gewarnt = True
        if boese_drin(): ab = i; break
    if b"SW_OK" in html:
        pruef("U10", "Wird sw.js ausgetauscht, warnt die geprüfte App sofort (bevor die veränderte App läuft)", gewarnt)
    HINWEISE.append("Grenze: Wird auch sw.js ausgetauscht (Schlüssel entfernt), läuft eine veränderte App "
                    + (f"ab dem {ab}. Neuladen." if ab else "nicht (in 4 Versuchen)."))
    print("HINWEIS  ", HINWEISE[-1])
    b.close()
srv.shutdown(); shutil.rmtree(WEB, ignore_errors=True)
ok = sum(1 for e in ERG if e[2])
with open(os.path.join(HIER, "bericht_update.md"), "w", encoding="utf-8") as f:
    f.write(f"# onemessagesecret: Nachweis Update-Schutz\n\nGeprüfte sw.js: SHA-256 {hashlib.sha256(open(os.path.join(APP, 'sw.js'), 'rb').read()).hexdigest()} (mit eingesetzten Test-Schlüsseln)\n\n")
    f.write(f"Ergebnis: {ok} von {len(ERG)} bestanden\n\n| Nr | Aussage | Ergebnis |\n|---|---|---|\n")
    for nr, a, o, i in ERG: f.write(f"| {nr} | {a} | {'bestanden' if o else 'FEHLER ' + i} |\n")
    if HINWEISE: f.write("\nHinweise (keine Prüfung):\n\n" + "".join(f"- {h}\n" for h in HINWEISE))
print(f"\nErgebnis: {ok} von {len(ERG)} bestanden")
sys.exit(0 if ok == len(ERG) else 1)
