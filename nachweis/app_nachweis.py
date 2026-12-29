#!/usr/bin/env python3
"""onemessagesecret: Nachweis-Tests für die App (Version 1.1: über Server A und B).

Startet die echte App (index.html) in zwei bis drei Browsern und lässt sie gegen den
ECHTEN Server-Code laufen: schema.sql wird in eine frische PostgreSQL-Datenbank geladen,
jede Server-Anfrage der App wird dort als Rolle "anon" ausgeführt (wie bei Supabase).
Alles, was die App an den Server schickt, wird mitgeschnitten und geprüft.

Aufruf:  python3 app_nachweis.py [Ordner mit index.html]
Braucht: Python 3.10+, playwright (pip install playwright; playwright install chromium),
         psycopg (pip install "psycopg[binary]"), PostgreSQL 15+ (PGHOST/PGPORT/PGUSER).
Ergebnis: Ausgabe hier und Datei bericht_app.md.
"""
import base64, functools, hashlib, http.server, json, os, re, secrets, shutil, subprocess, sys, tempfile, threading, time
import psycopg
from playwright.sync_api import sync_playwright

HIER = os.path.dirname(os.path.abspath(__file__))
APP = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HIER, ".."))
SCHEMA = os.path.join(HIER, "schema.sql")
PORT = 8799
PW = "Regen-Birne-42"
ERG = []          # (Nr, Aussage, ok, Info)
NETZ = []         # alle Anfragen: (Browser, URL, Inhalt)
HINWEISE = []     # Beobachtungen ohne Bewertung

def pruef(nr, aussage, ok, info=""):
    ERG.append((nr, aussage, bool(ok), info)); print(("BESTANDEN" if ok else "FEHLER   "), nr, aussage, ("  [" + info + "]") if info and not ok else "", flush=True)

# ---------------- Server: Server A + B + Datenbank (Version 1.1) ----------------
# Die App spricht nur mit Server A (vermittler.js). Der reicht verschlüsselt an Server B (gateway.ts) weiter,
# und der ruft die Funktionen aus schema.sql auf. Alles läuft hier lokal und echt (siehe testserver.py).
sys.path.insert(0, HIER)
import testserver, umschlag
ST = testserver.Stapel("onemessage_app_nachweis", SCHEMA, app_origin=f"http://localhost:{PORT}")
def rpc(name, args): return ST.rpc(name, args, {})
db = ST.db
SERVER = "https://server-b.test"   # nur ein Name für die Mitschrift: was Server B entschlüsselt bekommt
IPS = {}

# ---------------- Webserver für die App ----------------
# Der Update-Schutz (sw.js mit Schlüssel) wird in update_nachweis.py geprüft. Hier läuft sw.js ohne Schlüssel,
# damit die unsignierte Test-Umgebung nicht von der Sperrseite aufgehalten wird.
SW_TEST = re.sub(r"const KEYS=\[.*?\];", "const KEYS=[];", open(os.path.join(APP, "sw.js"), encoding="utf-8").read(), count=1, flags=re.S)

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
WEB = tempfile.mkdtemp()
for f in ("manifest.json",):
    if os.path.exists(os.path.join(APP, f)): shutil.copy(os.path.join(APP, f), WEB)
# Für die Prüfung werden NUR die Adresse von Server A und der öffentliche Schlüssel von Server B gegen die
# Werte des lokalen Nachbaus getauscht (die echten privaten Schlüssel hat niemand außer dem Betreiber).
# Danach werden die Prüfsummen der Skripte neu berechnet, sonst würde die CSP sie blockieren.
_h = open(os.path.join(APP, "index.html"), encoding="utf-8").read()
RELAY_ECHT = re.search(r'const RELAY="([^"]+)";', _h).group(1)
_h = _h.replace(f'const RELAY="{RELAY_ECHT}";', f'const RELAY="{ST.RELAY}";', 1)
_h, _n = re.subn(r'const GW_KID=\d+,GW_PKB=Uint8Array\.from\(atob\("[A-Za-z0-9_-]+"', f'const GW_KID={ST.pub["kid"]},GW_PKB=Uint8Array.from(atob("{ST.pub["x"]}"', _h); assert _n == 1
_h = _h.replace(f"connect-src {RELAY_ECHT} 'self';", f"connect-src {ST.RELAY} 'self';", 1)
_bl = re.findall(r"<script>(.*?)</script>", _h, re.S)
_h = re.sub(r"script-src (?:'sha256-[A-Za-z0-9+/=]+' ?)+'wasm-unsafe-eval';", "script-src " + " ".join("'sha256-" + base64.b64encode(hashlib.sha256(x.encode()).digest()).decode() + "'" for x in _bl) + " 'wasm-unsafe-eval';", _h, count=1)
open(os.path.join(WEB, "index.html"), "w", encoding="utf-8").write(_h)
open(os.path.join(WEB, "sw.js"), "w", encoding="utf-8").write(SW_TEST)
srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), functools.partial(H, directory=WEB))
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://localhost:{PORT}/index.html"
_csp = re.search(r'http-equiv="Content-Security-Policy" content="([^"]*)"', open(os.path.join(APP, "index.html"), encoding="utf-8").read()).group(1)
_ss = re.search(r"script-src ([^;]*)", _csp).group(1)
pruef("N24.1", "Strenge CSP: nur Skripte mit bekannter Prüfsumme, kein 'unsafe-inline', kein fremder Server", "'unsafe-inline'" not in _ss and "'sha256-" in _ss and "http" not in _ss and "default-src 'none'" in _csp)

ROH = []          # was Server A wirklich bekommt: (Browser, Bytes)
EINGRIFF = {}     # Browser -> Funktion(inhalt, antwort) für Prüfungen mit Funkloch oder bösem Server
def route_fuer(name):
    def route(r):
        roh = r.request.post_data_buffer or b""
        ROH.append((name, roh))
        try: inhalt, antwort = umschlag.oeffnen(ST.priv, roh)
        except Exception: return r.continue_()
        f = inhalt.get("f", "")
        ziel = SERVER + ("/functions/v1/notify" if f == "@notify" else "/gateway/herkunft" if f == "@herkunft" else "/rest/v1/rpc/" + f)
        NETZ.append((name, ziel, json.dumps(inhalt.get("a"))))
        if name in EINGRIFF and EINGRIFF[name](r, inhalt, antwort): return
        # Cloudflare trägt die Adresse des Handys ein; hier bekommt jeder Browser eine eigene Test-Adresse.
        r.continue_(headers={**r.request.headers, "cf-connecting-ip": IPS.setdefault(name, f"10.11.0.{len(IPS) + 1}")})
    return route

FEHLER = []
def browser(b, name):
    ctx = b.new_context(viewport={"width": 390, "height": 844})
    ctx.route(ST.RELAY + "/r/*", route_fuer(name))

    ctx.on("request", lambda q: None if q.url.startswith(ST.RELAY) else NETZ.append((name, q.url, q.post_data or "")))
    p = ctx.new_page()
    p.on("pageerror", lambda e: FEHLER.append(f"{name}: {e}"))
    return ctx, p

def warte(p, js, sek=40):
    for _ in range(sek * 4):
        try:
            if p.evaluate(js): return True
        except Exception: pass
        p.wait_for_timeout(250)
    return False

def anlegen(p):
    p.goto(URL); p.click("#start"); p.is_visible("#sugo") and p.click("#sugo"); p.fill("#pin1", PW); p.fill("#pin2", PW); p.click("#create .main")
    p.wait_for_selector("#home:not([hidden])", timeout=90000)
    p.evaluate("$('welcome')&&($('welcome').hidden=true)")
    return p.evaluate("me.id")

def sag(p, text):
    p.fill("#text", text); p.evaluate("$('send').requestSubmit()"); p.wait_for_timeout(600)

def blasen(p): return p.evaluate("[...document.querySelectorAll('#msgs .msg')].map(m=>m.innerText)")

def gegenseitig_pruefen(A, B, ida, idb):
    """A zeigt den Prüf-QR-Code, B scannt ihn (wie beim Treffen)."""
    A.evaluate("chat(%r)" % idb); A.wait_for_timeout(800)
    A.evaluate("info(true)"); A.click("#vqrshow")
    code = A.evaluate("(()=>{const [t,v]=Object.entries(me.vlinks).find(([,v])=>v.qr);return ['OM1',t,v.k,me.id,open.id,open.keys[open.id].out.replace(/-/g,'')].join('.')})()")
    A.click("#qrclose"); A.evaluate("info(false)")
    B.evaluate("handleScan(%r)" % code)
    return code

GERAET_DUMP = """async()=>{
  const b64=v=>{const u=new Uint8Array(v.buffer||v);let s='';for(let i=0;i<u.length;i++)s+=String.fromCharCode(u[i]);return btoa(s)};
  const enc=(k,v)=>(v instanceof ArrayBuffer||ArrayBuffer.isView(v))?b64(v):v;
  const out=[JSON.stringify(Object.fromEntries(Object.entries(localStorage)))];
  for(const d of await indexedDB.databases()){
    const db=await new Promise((r,j)=>{const q=indexedDB.open(d.name);q.onsuccess=()=>r(q.result);q.onerror=j});
    for(const s of db.objectStoreNames){
      const st=db.transaction(s).objectStore(s);
      const keys=await new Promise(r=>{const q=st.getAllKeys();q.onsuccess=()=>r(q.result)});
      const vals=await new Promise(r=>{const q=db.transaction(s).objectStore(s).getAll();q.onsuccess=()=>r(q.result)});
      out.push(JSON.stringify({store:s,keys,vals},enc));
    }
    db.close();
  }
  return out.join('\\n');
}"""

def kommt_vor(text, geheim):
    """Klartext, Base64 und URL-codiert."""
    varianten = {geheim, base64.b64encode(geheim.encode()).decode().rstrip("="), geheim.encode().hex()}
    return any(v in text for v in varianten)

with sync_playwright() as pw:
    b = pw.chromium.launch(**({"executable_path": os.environ["OM_CHROME"]} if os.environ.get("OM_CHROME") else {}))
    ca, A = browser(b, "A"); cb, B = browser(b, "B")
    ida = anlegen(A); idb = anlegen(B)
    print("Angelegt: A =", ida, " B =", idb, flush=True)
    pruef("N25.1", "Support: alle eingetragenen IDs gelten als offizieller Support, andere nicht; der Knopf ist nur da, wenn es einen gibt",
          A.evaluate("SUPPORT_IDS.every(isSup)&&!isSup('ABCDEFGH')&&!isSup('')&&(SUPPORT_IDS.length>0)===!document.getElementById('support').hidden"))

    # ---------- N1 Server kennt keine sichtbare ID ----------
    an_server = [x for x in NETZ if x[1].startswith(SERVER)]
    pruef("N1.1", "Die sichtbaren IDs gehen nie an den Server (nur abgeleitete 64-stellige Codes)",
          not any(i in x[2] or i in x[1] for x in an_server for i in (ida, idb)))
    sids = [r[0] for r in db("select id from public.users")]
    pruef("N1.2", "Der Server speichert pro Nutzer nur einen 64-stelligen Code statt der ID",
          len(sids) == 2 and all(re.fullmatch(r"[0-9a-f]{64}", s) for s in sids))

    # ---------- N2 Erst-Kontakt ----------
    A.click("[data-go=contacts]"); A.evaluate("openAdd&&openAdd()"); A.evaluate("$('newcontact').open=true")
    A.fill("#friend", idb); A.click("#add button"); warte(A, "open&&open.id===%r&&open.keys&&!!open.keys[%r]" % (idb, idb))
    erste = "ERSTE-" + secrets.token_hex(4)
    sag(A, erste)
    for _ in range(40):  # Version 1.1: erst warten, bis die erste Nachricht wirklich unterwegs ist (Verschlüsselung für Server B)
        if any(x[0] == "A" and x[1].endswith("/inbox_put2") for x in NETZ): break
        A.wait_for_timeout(250)
    A.wait_for_timeout(500)
    vorher = sum(1 for x in NETZ if x[0] == "A" and x[1].endswith("/inbox_put2"))
    zweite = "ZWEITE-" + secrets.token_hex(4)
    try: A.evaluate("post(open,%r)" % zweite)
    except Exception: pass
    A.wait_for_timeout(1500)
    nachher = sum(1 for x in NETZ if x[0] == "A" and x[1].endswith("/inbox_put2"))
    B.wait_for_timeout(3000); B.evaluate("home()")
    warte(B, "Object.keys(me.pending||{}).length>0||Object.keys(me.contacts||{}).length>0", 30)
    B.evaluate("chat(%r)" % ida); B.wait_for_timeout(1500)
    tb = " ".join(blasen(B))
    pruef("N2.1", "Ein Fremder kann genau eine Text-Nachricht schicken", erste in tb)
    pruef("N2.2", "Eine zweite Nachricht an einen unverifizierten Kontakt wird nicht verschickt",
          zweite not in tb and nachher == vorher, f"Umschläge vorher {vorher}, nachher {nachher}")

    # ---------- N3 Mittelsmann: Server tauscht Schlüssel aus, bevor C den Kontakt hinzufügt ----------
    cc, C = browser(b, "C"); idc = anlegen(C)
    cm, M = browser(b, "M"); idm = anlegen(M)   # M = Angreifer
    sid_b = C.evaluate("serverId(%r)" % idb); sid_m = M.evaluate("serverId(%r)" % idm)
    echt_b = db("select public_key from public.users where id=%s", sid_b)[0][0]
    echt_olm = db("select ik, sk from public.olm_ids where user_id=%s", sid_b)[0]
    db("update public.users set public_key=(select public_key from public.users where id=%s) where id=%s", sid_m, sid_b)
    db("update public.olm_ids set ik=m.ik, sk=m.sk from public.olm_ids m where m.user_id=%s and olm_ids.user_id=%s", sid_m, sid_b)
    C.click("[data-go=contacts]"); C.evaluate("$('newcontact').open=true")
    C.fill("#friend", idb); C.click("#add button"); warte(C, "open&&open.id===%r&&open.keys&&!!open.keys[%r]" % (idb, idb))
    hat_falschen = C.evaluate("me.contacts[%r]" % idb) == db("select public_key from public.users where id=%s", sid_m)[0][0]
    db("update public.users set public_key=%s where id=%s", echt_b, sid_b)
    db("update public.olm_ids set ik=%s, sk=%s where user_id=%s", echt_olm[0], echt_olm[1], sid_b)
    try: gegenseitig_pruefen(C, B, idc, idb)
    except Exception as e: print("  (Verifizieren:", e, ")")
    B.wait_for_timeout(4000); C.wait_for_timeout(1000)
    c_gruen = C.evaluate("!!((me.verified||{})[%r])" % idb); b_gruen = B.evaluate("!!((me.verified||{})[%r])" % idc)
    pruef("N3.1", "Tauscht der Server beim ersten Kontakt einen Schlüssel aus, schlägt die Verifizierung fehl (kein Grün)",
          hat_falschen and not c_gruen and not b_gruen, f"C hat Angreifer-Schlüssel: {hat_falschen}, C grün: {c_gruen}, B grün: {b_gruen}")
    C.evaluate("chat(%r)" % idb); C.wait_for_timeout(800)
    pruef("N3.2", "Ohne bestandene Verifizierung bleibt das Schreiben gesperrt (nach der ersten Nachricht)",
          C.evaluate("!canWrite(open,%r)" % idb))

    # ---------- N4 Gegenseitige Prüfung und Verschlüsselung ----------
    gegenseitig_pruefen(A, B, ida, idb)
    ok = warte(A, "(me.vby||{})[%r]&&(me.verified||{})[%r]" % (idb, idb), 30) and warte(B, "(me.vby||{})[%r]&&(me.verified||{})[%r]" % (ida, ida), 30)
    pruef("N4.1", "Mit dem echten Code (QR beim Treffen) sind beide Seiten verifiziert", ok)
    A.evaluate("chat(%r)" % idb); A.wait_for_timeout(800); B.evaluate("chat(%r)" % ida); B.wait_for_timeout(800)
    geheim = "GEHEIM-" + secrets.token_hex(6)
    kurz_vorher = len(NETZ)
    sag(A, geheim + " kurz")
    sag(A, "y" * 500)
    lang = geheim + "-LANG " + ("x" * 1500)
    sag(A, lang)
    angekommen = warte(B, "[...document.querySelectorAll('#msgs .msg')].some(m=>m.innerText.includes(%r))" % (geheim + "-LANG"), 40)
    pruef("N4.2", "Nachrichten kommen beim Empfänger lesbar an", angekommen and geheim + " kurz" in " ".join(blasen(B)))
    alles = "\n".join(x[1] + "\n" + x[2] for x in NETZ)
    pruef("N4.3", "Der Nachrichtentext geht nie im Klartext über das Netz (alle Anfragen mitgeschnitten)", not kommt_vor(alles, geheim))
    umschlaege = [json.loads(x[2]) for x in NETZ if x[1].endswith("/inbox_put2")]
    laengen = sorted({len(u["p_env"]) for u in umschlaege})
    neue = [len(json.loads(x[2])["p_env"]) for x in NETZ[kurz_vorher:] if x[1].endswith("/inbox_put2") and x[0] == "A"]
    pruef("N4.4", "Alle Umschläge haben eine von vier festen Größen; Texte bis 500 Buchstaben sind von außen gleich groß, längere fallen in die nächste feste Größe",
          set(laengen) <= {2856, 21972, 174888, 699176} and neue[:3] == [2856, 2856, 21972], f"Größen: {laengen}, die drei Nachrichten: {neue[:3]}")
    pruef("N4.5", "Umschläge nennen den Absender nicht (weder ID noch Server-Code von A im Umschlag)",
          not any(ida in u["p_env"] or sids[0] in u["p_env"] or sids[1] in u["p_env"] for u in umschlaege)
          and set(umschlaege[0].keys()) == {"p_box", "p_env", "p_pow"})
    in_db = db("select env from public.inbox")
    pruef("N4.6", "Auf dem Server liegt nichts im Klartext (Briefkasten-Tabelle durchsucht)", not any(kommt_vor(r[0], geheim) for r in in_db))

    # ---------- N5 Bekannter Schlüssel kann nicht ausgetauscht werden ----------
    vorher_k = A.evaluate("JSON.stringify([me.contacts[%r],(me.olmc||{})[%r]])" % (idb, idb))
    db("update public.users set public_key=(select public_key from public.users where id=%s) where id=%s", sid_m, sid_b)
    db("update public.olm_ids set ik=m.ik, sk=m.sk from public.olm_ids m where m.user_id=%s and olm_ids.user_id=%s", sid_m, sid_b)
    nach_tausch = "NACH-TAUSCH-" + secrets.token_hex(4)
    sag(A, nach_tausch)
    bekommen = warte(B, "[...document.querySelectorAll('#msgs .msg')].some(m=>m.innerText.includes(%r))" % nach_tausch, 30)
    nachher_k = A.evaluate("JSON.stringify([me.contacts[%r],(me.olmc||{})[%r]])" % (idb, idb))
    pruef("N5.1", "Tauscht der Server später den Schlüssel eines verifizierten Kontakts, benutzt die App weiter den alten",
          vorher_k == nachher_k and bekommen)
    db("update public.users set public_key=%s where id=%s", echt_b, sid_b)
    db("update public.olm_ids set ik=%s, sk=%s where user_id=%s", echt_olm[0], echt_olm[1], sid_b)
    A.evaluate("me.verified={...me.verified,[%r]:'0000'};gate()" % idb); A.evaluate("chat(%r)" % idb); A.wait_for_timeout(1200)
    pruef("N5.2", "Passt der Schlüssel nicht mehr zur Verifizierung, sperrt die App das Schreiben (simuliert)",
          A.evaluate("!canWrite(open,%r)" % idb) and A.is_visible("#vbar"))
    # Prüfung wiederherstellen: erneut per QR
    gegenseitig_pruefen(A, B, ida, idb); warte(A, "(me.verified||{})[%r]&&canWrite(open,%r)" % (idb, idb), 30)
    A.evaluate("chat(%r)" % idb); A.wait_for_timeout(800)

    # ---------- N6 Selbstlöschen und Einmal-Foto ----------
    weg = "SELBST-" + secrets.token_hex(4)
    A.evaluate("post(open,%r,{ttl:20})" % weg)
    warte(B, "[...document.querySelectorAll('#msgs .msg')].some(m=>m.innerText.includes(%r))" % weg, 30)
    da_b = B.evaluate("[...document.querySelectorAll('#msgs .msg')].some(m=>m.innerText.includes(%r))" % weg)
    B.wait_for_timeout(26000)
    weg_a = A.evaluate("chatMsgs(open.id).then(l=>!l.some(r=>(r.text||'').includes(%r)))" % weg)
    weg_b = B.evaluate("chatMsgs(open.id).then(l=>!l.some(r=>(r.text||'').includes(%r)))" % weg)
    pruef("N6.1", "Selbstlöschende Nachricht verschwindet nach der Zeit auf beiden Geräten", da_b and weg_a and weg_b)
    A.evaluate("onceNext=true")
    A.evaluate("""(async()=>{const c=document.createElement('canvas');c.width=300;c.height=200;const g=c.getContext('2d');g.fillStyle='#3a7';g.fillRect(0,0,300,200);
      const b=await new Promise(r=>c.toBlob(r,'image/jpeg',.8));const f=new File([b],'x.jpg',{type:'image/jpeg'});const dt=new DataTransfer();dt.items.add(f);$('file').files=dt.files;await $('file').onchange()})()""")
    A.wait_for_timeout(500); A.click("#ppgo")  # erst Vorschau, dann senden
    A.wait_for_timeout(2500)
    pruef("N6.2", "Einmal-Foto: Der Absender behält das Bild nicht",
          A.evaluate("chatMsgs(open.id).then(l=>l.filter(r=>r.text.startsWith(ONCE)).length>0&&l.filter(r=>r.text.startsWith(ONCE)).every(r=>!onceOf(r.text).p))"))
    warte(B, "!!document.querySelector('#msgs .msg.oncemsg .once.ready')", 30)
    B.click("#msgs .msg.oncemsg .once"); B.wait_for_timeout(800); B.click("#viewer"); B.wait_for_timeout(1500)
    pruef("N6.3", "Einmal-Foto: Nach dem Ansehen ist das Bild auch beim Empfänger gelöscht",
          B.evaluate("chatMsgs(open.id).then(l=>l.filter(r=>r.text.startsWith(ONCE)).length>0&&l.filter(r=>r.text.startsWith(ONCE)).every(r=>!onceOf(r.text).p))"))

    # ---------- N7 Speicher auf dem Handy ----------
    A.evaluate("flushSave()"); B.evaluate("flushSave()"); A.wait_for_timeout(500)
    dump_a = A.evaluate(GERAET_DUMP); dump_b = B.evaluate(GERAET_DUMP)
    pruef("N7.1", "Nachrichten liegen auf dem Gerät nicht im Klartext (Speicher und Datenbank durchsucht)",
          not kommt_vor(dump_a, geheim) and not kommt_vor(dump_b, geheim))
    pruef("N7.2", "Das Passwort liegt nirgends auf dem Gerät", PW not in dump_a and PW not in dump_b)
    aussen = A.evaluate("Object.keys(JSON.parse(localStorage.getItem(STORE)))")
    erlaubt = set(A.evaluate("[...PLAIN]")) | {"vault"}
    pruef("N7.3", "Unverschlüsselt sind nur Felder für Sperrbildschirm und Aussehen, alles andere im Tresor",
          set(aussen) <= erlaubt and "vault" in aussen and "contacts" not in aussen, "offen: " + ", ".join(sorted(aussen)))
    pruef("N7.4", "Kein privater Schlüssel im Klartext auf dem Gerät (kein JWK-Feld d)", '"d":"' not in dump_a and '"d":"' not in dump_b)
    pruef("N7.5", "Passwort-Schlüssel mit Argon2id (64 MiB, 3 Durchgänge)",
          A.evaluate("me.kdf==='a2'&&/argon2id\\(\\{[^}]*iterations:3,memorySize:65536/.test(pwKey.toString())"))
    pruef("N7.6", "Auf dem Gerät steht nirgends lesbar, mit wem man schreibt (keine Kontakt-ID in Speicher oder Nachrichten-Datenbank)",
          idb not in dump_a and ida not in dump_b and A.evaluate("tx('msgs','readonly',o=>o.getAllKeys()).then(k=>k.length>0&&k.every(x=>x.startsWith('#')))"))

    # ---------- N8 Anmeldung ----------
    otps = [json.loads(x[2]).get("p_otp") for x in NETZ if x[1].endswith("/login")]
    pruef("N8.1", "Die App meldet sich mit Einmal-Codes an, jeder Code nur einmal", len(otps) >= 2 and len(otps) == len(set(otps)), f"{len(otps)} Anmeldungen")
    pruef("N8.2", "Auf dem Server ist für alle Nutzer die Einmal-Code-Kette eingerichtet",
          all(r[0] for r in db("select chain_tip is not null from public.users")))

    # ---------- N11 Schutz vor Fremden mit veränderter App, Links nur mit Rückfrage ----------
    # F = Fremder, der die Sperren in seiner eigenen App ausgebaut hat. O = Opfer, W = weitere Person.
    _, F = browser(b, "F"); _, O = browser(b, "O"); _, W = browser(b, "W")
    idf = anlegen(F); ido = anlegen(O); idw = anlegen(W)
    stand = "chatMsgs(%r).then(l=>!!((l[0].st||{})[%r]||{}).dv)" % (ido, ido)
    F.evaluate("addContact(%r).then(()=>chat(%r))" % (ido, ido)); F.wait_for_timeout(1500)
    F.evaluate("post(open,'Hallo',{ttl:3600})"); warte(O, "!!(me.pending||{})[%r]" % idf); O.wait_for_timeout(1000)
    O.evaluate("chat(%r)" % idf); O.wait_for_timeout(2500); F.wait_for_timeout(8000)
    pruef("N11.1", "Ein Fremder erfährt nicht, dass oder wann seine erste Nachricht geöffnet wurde (auch nicht mit Selbstlösch-Uhr)",
          O.evaluate("chatMsgs(%r).then(l=>l[0].readSent&&!!l[0].end)" % idf) and not F.evaluate(stand))
    O.evaluate("home()")
    F.evaluate("""(async()=>{const p=await pair(%r),k=await keyInfo(%r,p.sid);me.tofu={...me.tofu,[%r]:k.fp};window.P=p;
      const g=randomId();window.G=g;me.groups={...me.groups,[g]:{name:'Support One Message',members:[me.id,%r]}};
      for(let i=1;i<=4;i++){const u=randomId();await send(P,groupHead(g,u)+'SPAM-'+i,false,{u,s:Date.now()})}
      await send(P,PROFILE+JSON.stringify({n:'Kund\u0435nd1enst',p:'',q:{k:me.pq.pk,a:me.pq.at}}),true)})()""" % (ido, ido, ido, ido))
    O.wait_for_timeout(9000); sid_o = O.evaluate("mySid")
    angekommen = not db("select 1 from public.inbox where box=%s", sid_o)
    pruef("N11.2", "Ein Fremder kann niemanden in eine Gruppe stecken und so die Grenze von einer Nachricht umgehen",
          angekommen and O.evaluate("Object.keys(me.groups||{}).length===0&&tx('msgs','readonly',o=>o.count()).then(n=>n===1)"))
    pruef("N11.3", "Ein Fremder kann sich nicht „Support“ nennen, auch nicht mit ähnlichen Zeichen; normale Namen gehen",
          O.evaluate("who(%r)===%r" % (idf, idf)) and O.evaluate("['Support','KUNDEN DIENST','Kund3nd1enst','0ne Message','Support','Offizieller Support','Support-Team','Technischer Support'].every(reservedName)&&['Lena','Klaus Dienst','Simone','Olaf 2','Мария'].every(x=>!reservedName(x)&&safeName(x)===x)"))
    pruef("N11.4", "Quantenschutz gilt erst als bestätigt, wenn der Kontakt verifiziert ist", O.evaluate("!!(me.pqa||{})[%r]&&pqState(%r)==='srv'" % (idf, idf)))

    # Einladungslink
    link = F.evaluate("inviteUrl(G)")
    def mit_link(p, u):
        p.goto("about:blank"); p.goto(u); p.wait_for_timeout(1200); p.fill("#pin", PW); p.evaluate("$('unlock').requestSubmit()")
        return warte(p, "!$('confirm').hidden", 30)
    frage = mit_link(W, link); text = W.inner_text("#confirm"); W.click("#cfno"); W.wait_for_timeout(3000); F.wait_for_timeout(6000)
    pruef("N11.5", "Einladungslink öffnen verrät die eigene ID nicht: erst Rückfrage, bei Abbruch geht nichts raus",
          frage and idf in text and not F.evaluate("!!me.contacts[%r]" % idw) and not W.evaluate("!!me.contacts[%r]||mineOk(%r)" % (idf, idf)))
    frage = mit_link(W, link); W.click("#cfok")
    an = warte(F, "!!((me.joinReq||{})[G]||{})[%r]" % idw, 40)
    F.evaluate("void joinAccept(G,%r)" % idw); F.wait_for_timeout(800); F.click("#cfok")
    drin = warte(W, "Object.keys(me.groups||{}).length===1", 40)
    pruef("N11.6", "Nach der Zustimmung klappt der Beitritt: Anfrage kommt an, Aufnahme geht, Gruppe erscheint", frage and an and drin)

    # Prüf-Link
    F.evaluate("home()"); F.evaluate("chat(%r)" % ido); F.wait_for_timeout(1500)
    frage = mit_link(O, F.evaluate("makeVLink(open)")); text = O.inner_text("#confirm"); O.click("#cfno"); O.wait_for_timeout(1500)
    pruef("N11.7", "Prüf-Link öffnen macht niemanden von allein grün: Rückfrage mit der ID, Abbruch ändert nichts",
          frage and idf in text and not O.evaluate("!!(me.verified||{})[%r]" % idf) and O.evaluate("!!me.pending[%r]" % idf))
    frage = mit_link(O, F.evaluate("makeVLink(open)")); O.click("#cfok")
    gruen = warte(O, "!!(me.verified||{})[%r]" % idf, 30) and warte(F, "!!(me.verified||{})[%r]" % ido, 30)
    pruef("N11.8", "Nach der Zustimmung verifiziert der Link beide Seiten; erst jetzt geht die zurückgehaltene Quittung raus",
          frage and gruen and warte(F, stand, 30))

    # Treffen-QR läuft ab
    F.evaluate("chat(%r)" % idw); F.wait_for_timeout(1500); F.evaluate("info(true)"); F.evaluate("showVerifyQr()")
    code = F.evaluate("(()=>{const [t,v]=Object.entries(me.vlinks).find(([,v])=>v.qr&&v.id===%r);return ['OM1',t,v.k,me.id,open.id,open.keys[open.id].out.replace(/-/g,'')].join('.')})()" % idw)
    F.evaluate("(()=>{for(const v of Object.values(me.vlinks))if(v.qr)v.exp=Date.now()-60000;save()})()")
    W.evaluate("handleScan(%r)" % code); warte(W, "!!(me.verified||{})[%r]" % idf, 20); F.wait_for_timeout(8000)
    pruef("N11.9", "Ein abgelaufener Prüf-Code vom Treffen macht beim Zeigenden niemanden mehr grün", not F.evaluate("!!(me.verified||{})[%r]" % idw))

    # ---------- N12 Alltag: Bearbeiten, erneut senden, Links, Entwürfe, Aufnahme, Foto-Vorschau ----------
    A.evaluate("chat(%r)" % idb); B.evaluate("chat(%r)" % ida); A.wait_for_timeout(1500)
    sag(A, "Treffen um 17 Uhr"); warte(B, "[...document.querySelectorAll('#msgs .msg')].some(m=>m.innerText.includes('Treffen um 17 Uhr'))")
    hol = "(async()=>{const k=[...open.bubbles.values()].find(e=>e.rec.text.includes(%r));return k&&k.rec.u})()"
    u1 = A.evaluate(hol % "Treffen um 17 Uhr")
    A.evaluate("(()=>{selected=[...open.bubbles.values()].find(e=>e.rec.u===%r);$('editbtn').click()})()" % u1)
    feld = A.input_value("#text"); sag(A, "Treffen um 18 Uhr")
    neu = warte(B, "(()=>{const t=$('msgs').innerText;return t.includes('Treffen um 18 Uhr')&&t.includes('bearbeitet')&&!t.includes('Treffen um 17 Uhr')})()")
    pruef("N12.1", "Bearbeiten: Der neue Text ersetzt den alten auf beiden Geräten und ist als „bearbeitet“ markiert",
          feld == "Treffen um 17 Uhr" and neu and A.evaluate("$('msgs').innerText.includes('bearbeitet')"))
    edit = "send(open.peers[0],REACT+JSON.stringify({id:%r,e:EDIT,n:%r}),true)"
    B.evaluate("(async()=>{const r=await getMsg(%r);r.at=Date.now()-20*60000;await putMsg(r)})()" % (ida + ":" + u1))
    A.evaluate(edit % (u1, "Zu spät geändert")); sag(B, "Nachricht von B"); warte(A, "$('msgs').innerText.includes('Nachricht von B')")
    u2 = B.evaluate(hol % "Nachricht von B"); A.evaluate(edit % (u2, "Von A untergeschoben")); B.wait_for_timeout(7000)
    alle = B.evaluate("(async()=>JSON.stringify(await chatMsgs(%r)))()" % ida)
    pruef("N12.2", "Nach 15 Minuten lässt sich nichts mehr ändern, und niemand kann Nachrichten der anderen Person ändern",
          "Zu spät geändert" not in alle and "untergeschoben" not in alle and "Nachricht von B" in alle)
    _, G = browser(b, "G"); idg = anlegen(G); G.evaluate("addContact(%r)" % idb); G.evaluate("chat(%r)" % idb); G.wait_for_timeout(1500)
    sag(G, "Erste Nachricht von G"); warte(B, "!!(me.pending||{})[%r]" % idg)
    u3 = G.evaluate(hol % "Erste Nachricht")
    G.evaluate("me.tofu={...me.tofu,[open.id]:open.keys[open.id].fp}")  # G hat die Sperre in seiner eigenen App ausgebaut
    G.evaluate(edit % (u3, "Zweite Nachricht getarnt")); B.wait_for_timeout(7000)
    alle = B.evaluate("(async()=>JSON.stringify(await chatMsgs(%r)))()" % idg)
    pruef("N12.3", "Ein Fremder kann mit „Bearbeiten“ keine zweite Nachricht einschleusen", "Erste Nachricht" in alle and "getarnt" not in alle)

    sperre = lambda r: r.abort()
    EINGRIFF["A"] = lambda r, i, a: (r.abort(), True)[1]; sag(A, "Im Funkloch geschrieben")
    weg = warte(A, "$('msgs').innerText.includes('Nicht gesendet')"); EINGRIFF.pop("A")
    u4 = A.evaluate(hol % "Im Funkloch")
    wieder = "(()=>{selected=[...open.bubbles.values()].find(e=>e.rec.u===%r);return %s})()"
    sichtbar = A.evaluate(wieder % (u4, "stuck(selected.rec)"))
    A.evaluate(wieder % (u4, "$('retrybtn').onclick()")); an = warte(B, "$('msgs').innerText.includes('Im Funkloch')")
    A.evaluate("(async()=>{const r=await getMsg('me:'+%r);r.st={};await resend(open,r)})()" % u4); B.wait_for_timeout(7000)
    pruef("N12.4", "Nicht gesendete Nachrichten lassen sich erneut senden und kommen nie doppelt an",
          weg and sichtbar and an and B.evaluate("[...document.querySelectorAll('#msgs .msg')].filter(m=>m.innerText.includes('Im Funkloch')).length") == 1
          and not A.evaluate("$('msgs').innerText.includes('Nicht gesendet')"))

    n0 = len(NETZ); sag(A, "Schau mal https://boese.example/@signal.org.html) und javascript:alert(1)"); warte(B, "!!document.querySelector('#msgs .lnk')")
    B.evaluate("window.offen=[];window.open=(...x)=>{offen.push(x)};0"); links = B.evaluate("[...document.querySelectorAll('#msgs .lnk')].map(x=>[x.getAttribute('aria-label'),x.textContent,x.querySelector('b').textContent])")
    B.evaluate("document.querySelector('#msgs .lnk').click()"); B.wait_for_timeout(400); text = B.inner_text("#cftitle"); B.click("#cfno"); B.wait_for_timeout(300)
    vorher = B.evaluate("offen.length"); B.evaluate("document.querySelector('#msgs .lnk').click()"); B.wait_for_timeout(400); B.click("#cfok"); B.wait_for_timeout(300)
    off = B.evaluate("offen")
    pruef("N12.5", "Links öffnen erst nach Rückfrage mit der echten Adresse, ohne Vorschau und ohne Herkunft zu verraten",
          links == [["https://boese.example/@signal.org.html", "boese.example/@signal.org…", "boese.example"]] and text == "boese.example öffnen?" and vorher == 0 and len(off) == 1 and "noreferrer" in off[0][2]
          and not any("boese.example" in x[1] for x in NETZ[n0:]))

    ANDERER = idg; A.evaluate("addContact(%r)" % idg)
    A.evaluate("$('text').focus()"); A.fill("#text", "Nur für B gedacht"); A.evaluate("home()"); A.evaluate("tab('chats')"); A.wait_for_timeout(800); liste = A.inner_text("#home")
    A.evaluate("chat(%r)" % ANDERER); A.wait_for_timeout(800); fremd_feld = A.input_value("#text"); A.evaluate("chat(%r)" % idb); A.wait_for_timeout(800)
    zurueck = A.input_value("#text"); A.evaluate("flushSave()"); A.wait_for_timeout(500); roh = A.evaluate("JSON.stringify(localStorage)")
    pruef("N12.6", "Ein angefangener Text bleibt in seinem Chat, landet nie in einem anderen und liegt nur verschlüsselt auf dem Gerät",
          zurueck == "Nur für B gedacht" and fremd_feld == "" and "Entwurf" in liste and "Nur für B" not in roh,
          f"zurück: {zurueck!r}, anderer Chat: {fremd_feld!r}, Liste: {liste[:300]!r}, Klartext im Speicher: {'Nur für B' in roh}")
    A.evaluate("$('text').value='Erste'"); A.evaluate("$('send').requestSubmit()"); A.fill("#text", "Schon die nächste"); A.wait_for_timeout(3000)
    rest = A.input_value("#text"); A.fill("#text", "")
    pruef("N12.7", "Was man während des Sendens weiterschreibt, geht nicht verloren", rest == "Schon die nächste")

    n0 = A.evaluate("open.bubbles.size"); A.evaluate("""(async()=>{const c=document.createElement('canvas');c.width=400;c.height=300;c.getContext('2d').fillRect(0,0,400,300);
      const bl=await new Promise(r=>c.toBlob(r,'image/png'));const d=new DataTransfer();d.items.add(new File([bl],'x.png',{type:'image/png'}));$('file').files=d.files;await $('file').onchange({target:$('file')})})()"""); A.wait_for_timeout(1500)
    zeigt = A.is_visible("#photoprev"); n1 = A.evaluate("open.bubbles.size"); A.click("#ppx"); A.wait_for_timeout(1000)
    pruef("N12.8", "Ein Foto wird erst gezeigt und geht nur nach dem Antippen von Senden raus", zeigt and n0 == n1 == A.evaluate("open.bubbles.size") and not A.evaluate("$('ppimg').src"))

    # ---------- N13 Ordnung: Stumm auf Zeit, Archiv, Merken, mehrere Fotos ----------
    A.evaluate("home()"); A.evaluate("tab('contacts')"); A.evaluate("window.kopie='';navigator.clipboard.writeText=async t=>{window.kopie=t};0"); A.click("#mecon"); A.wait_for_timeout(300)
    oben = A.evaluate("$('mecon').getBoundingClientRect().top<$('q2').getBoundingClientRect().top&&$('meconid').textContent===me.id"); A.evaluate("tab('chats')"); A.click("#navset"); A.wait_for_timeout(500)
    pruef("N13.1", "Eigene ID steht oben bei den Kontakten und lässt sich kopieren, das Zahnrad öffnet die Einstellungen",
          oben and A.evaluate("kopie===me.id") and A.is_visible("#guard"))
    A.evaluate("home()"); A.evaluate("tab('chats')"); A.evaluate("muteAsk(%r,list)" % idb); A.click("#cplist .optrow:first-child")
    stumm = A.evaluate("isMuted(%r)" % idb); A.evaluate("(()=>{me.muted={...me.muted,[%r]:Date.now()-1000}})()" % idb)
    pruef("N13.2", "Stumm auf Zeit: gilt sofort und endet von allein", stumm and not A.evaluate("isMuted(%r)" % idb))
    A.evaluate("setArch(%r,true)" % idb); A.wait_for_timeout(300); n_vor = A.evaluate("document.querySelectorAll('#chats .swipe').length")
    B.evaluate("home()"); B.evaluate("chat(%r)" % ida); B.wait_for_timeout(1200); sag(B, "Ins Archiv geschrieben")
    neu_da = warte(A, "((me.unread||{})[%r]||0)>0&&$('archrow').innerText.includes('neu')" % idb); A.click("#archrow"); A.wait_for_timeout(300)
    im_archiv = A.evaluate("document.querySelectorAll('#chats .swipe').length"); A.evaluate("setArch(%r,false)" % idb); A.wait_for_timeout(300)
    pruef("N13.3", "Archiv: Der Chat ist aus der Liste, Nachrichten kommen trotzdem an und werden angezeigt, zurückholen geht",
          neu_da and im_archiv == 1 and A.evaluate("document.querySelectorAll('#chats .swipe').length") == n_vor + 1)
    A.evaluate("chat(%r)" % idb); warte(A, "$('msgs').innerText.includes('Ins Archiv geschrieben')"); A.wait_for_timeout(9000); n0 = len(NETZ)  # erst die Lesebestätigung abwarten
    A.evaluate("selected=[...open.bubbles.values()].find(e=>e.rec.text==='Ins Archiv geschrieben');$('starbtn').onclick()"); A.wait_for_timeout(800)
    stern = A.evaluate("!!document.querySelector('#msgs .star')"); senden = [x for x in NETZ[n0:] if x[0] == "A" and x[1].endswith("/inbox_put2")]
    A.evaluate("home()"); A.evaluate("tab('settings')"); A.evaluate("page('stars')"); warte(A, "$('starlist').children.length===1"); liste = A.inner_text("#starlist"); A.click("#starlist .hitrow"); A.wait_for_timeout(1200)
    pruef("N13.4", "Merken bleibt auf dem Gerät: nichts geht an den Kontakt, die Nachricht ist unter „Gemerkt“ und lässt sich öffnen",
          stern and not senden and "Ins Archiv" in liste and A.evaluate("!!open&&open.id===%r" % idb), f"Stern {stern}, gesendet {len(senden)}, Liste {liste!r}")
    B.evaluate("home()"); B.evaluate("chat(%r)" % ida); B.wait_for_timeout(1200); b0 = B.evaluate("document.querySelectorAll('#msgs .msg.pic').length")
    A.evaluate("""(async()=>{const d=new DataTransfer();for(const f of ['#c33','#3c3','#33c']){const c=document.createElement('canvas');c.width=400;c.height=300;const g=c.getContext('2d');g.fillStyle=f;g.fillRect(0,0,400,300);
      d.items.add(new File([await new Promise(r=>c.toBlob(r,'image/png'))],'x.png',{type:'image/png'}))}$('file').files=d.files;await $('file').onchange()})()"""); A.wait_for_timeout(500)
    drei = A.evaluate("document.querySelectorAll('#pps button').length"); A.click("#ppdel"); A.click("#ppgo")
    pruef("N13.5", "Mehrere Fotos auf einmal: erst ansehen, einzelne weglassen, der Rest kommt an",
          drei == 3 and warte(B, "document.querySelectorAll('#msgs .msg.pic').length===%d" % (b0 + 2)))

    # ---------- N14 Kontakt-Profil, Vorschau der Darstellung, Fotos ansehen ----------
    A.evaluate("home()"); A.evaluate("chat(%r)" % idb); A.wait_for_timeout(1200); A.evaluate("info(true)"); A.wait_for_timeout(600)
    zu = not A.is_visible("#secbox"); A.click("#kvtrust"); A.wait_for_timeout(300); auf = A.is_visible("#secsum") and "Verifiziert" in A.inner_text("#kvtrust")
    A.evaluate("addContact(%r)" % idg); A.evaluate("chat(%r)" % idg); A.wait_for_timeout(1500); A.evaluate("info(true)"); A.wait_for_timeout(600)
    pruef("N14.1", "Kontakt-Profil: Verifizierte Kontakte zeigen eine ruhige Zeile, bei unverifizierten sind die Prüf-Schritte sofort offen",
          zu and auf and A.is_visible("#vqrshow") and "Nicht verifiziert" in A.inner_text("#kvtrust"))
    A.evaluate("home()"); A.evaluate("tab('settings')"); A.evaluate("page('look')"); A.wait_for_timeout(400); f1 = A.evaluate("getComputedStyle(document.querySelector('#lpb .r')).backgroundImage+getComputedStyle(document.querySelector('#lpb .r')).backgroundColor")
    A.evaluate("me.accent='violet';save();look()"); A.wait_for_timeout(300); f2 = A.evaluate("getComputedStyle(document.querySelector('#lpb .r')).backgroundImage+getComputedStyle(document.querySelector('#lpb .r')).backgroundColor")
    A.evaluate("me.accent='green';save();look()"); pruef("N14.2", "Die Vorschau in Darstellung ändert sich sofort mit", f1 != f2)
    A.evaluate("home()"); A.evaluate("chat(%r)" % idb); A.wait_for_timeout(1500); n = A.evaluate("document.querySelectorAll('#msgs .msg.pic').length")
    A.evaluate("[...document.querySelectorAll('#msgs .msg.pic img')].at(-1).click()"); A.wait_for_timeout(600); s1 = A.evaluate("galImg.src"); z1 = A.inner_text("#galn")
    def ziehen(x1, y1, x2, y2):
        A.mouse.move(x1, y1); A.mouse.down(); A.mouse.move((x1 + x2) / 2, (y1 + y2) / 2, steps=4); A.mouse.move(x2, y2, steps=4); A.mouse.up(); A.wait_for_timeout(400)
    ziehen(80, 420, 330, 430); s2 = A.evaluate("galImg.src"); A.mouse.dblclick(200, 420); A.wait_for_timeout(500); gross = A.evaluate("gal.z"); A.mouse.dblclick(200, 420); A.wait_for_timeout(500)
    n0 = len(NETZ); A.click("#galsave"); A.wait_for_timeout(300); warnt = "nicht geschützt" in A.inner_text("#cftext")
    with A.expect_download() as dl: A.click("#cfok")
    name = dl.value.suggested_filename; ziehen(200, 300, 205, 560)
    pruef("N14.3", "Fotos: wischen, zoomen und durch Ziehen schließen geht; Speichern warnt vorher, und der Dateiname verrät nichts",
          n >= 2 and s1 != s2 and z1 == f"{n} von {n}" and gross > 2 and warnt and re.fullmatch(r"Foto-[A-Za-z0-9]{1,6}\.jpg", name) and not A.is_visible("#viewer"),
          f"{n} Fotos, {z1}, Zoom {gross}, {name}")

    # ---------- N15 Videos ----------
    A.evaluate("home()"); A.evaluate("chat(%r)" % idb); B.evaluate("home()"); B.evaluate("chat(%r)" % ida); A.wait_for_timeout(1500); n0 = len(NETZ)
    A.evaluate("""(async()=>{const c=document.createElement('canvas');c.width=1280;c.height=720;const g=c.getContext('2d'),ac=new AudioContext(),o=ac.createOscillator(),d=ac.createMediaStreamDestination();o.connect(d);o.start();
      const st=c.captureStream(30);st.addTrack(d.stream.getAudioTracks()[0]);const r=new MediaRecorder(st,{mimeType:'video/webm;codecs=vp8,opus',videoBitsPerSecond:6e6}),p=[];r.ondataavailable=e=>p.push(e.data);r.start();
      const t0=Date.now();await new Promise(ok=>{const f=()=>{for(let i=0;i<300;i++){g.fillStyle='rgb('+[0,0,0].map(()=>Math.random()*255|0)+')';g.fillRect(Math.random()*1280,Math.random()*720,90,90)}if(Date.now()-t0<4000)requestAnimationFrame(f);else ok()};f()});
      const s=new Promise(ok=>r.onstop=ok);r.stop();await s;o.stop();window.VORLAGE=new File([...p,'GPSGEHEIM52.5200N13.4050E'],'IMG_2026.webm',{type:'video/webm'});
      const dt=new DataTransfer();dt.items.add(VORLAGE);$('vfile').files=dt.files;$('vfile').onchange()})()"""); A.wait_for_timeout(1500)
    zeigt = A.is_visible("#vidprev"); A.fill("#vpt", "Mein Video"); A.click("#vpgo")
    da = warte(B, "!!document.querySelector('#msgs .msg.vid')", 90); fertig = warte(A, "[...open.bubbles.values()].some(e=>isVid(e.rec)&&Object.values(e.rec.st||{}).some(x=>x.srv))", 60)
    gleich = da and fertig and B.evaluate("(async()=>{const r=[...open.bubbles.values()].find(e=>isVid(e.rec)).rec;return await sha64(await bigGet('v',r.mid))===vidInfo(r).x})()")
    B.evaluate("document.querySelector('#msgs .msg.vid img').click()"); spielt = warte(B, "$('vyv').videoWidth>0&&$('vyv').currentTime>0.2", 20); B.evaluate("vidClose()")
    groessen = {len(json.loads(x[2])["p_env"]) for x in NETZ[n0:] if x[1].endswith("/inbox_put2")}
    ohne = A.evaluate("(async()=>{const r=[...open.bubbles.values()].find(e=>isVid(e.rec)).rec;return !atob(await bigGet('v',r.mid)).includes('GPSGEHEIM')&&!r.text.includes('IMG_')})()")
    pruef("N15.1", "Ein Video kommt vollständig an und lässt sich abspielen; unterwegs sieht es aus wie andere große Umschläge",
          zeigt and gleich and spielt and groessen <= {2856, 21972, 174888, 699176}, f"Vorschau {zeigt}, da {da}, gleich {gleich}, spielt {spielt}, {groessen}")
    pruef("N15.2", "Das Video wird neu gezeichnet: Ort, Gerät und Dateiname aus dem Original gehen nicht mit", ohne)
    vmid = B.evaluate("[...open.bubbles.values()].find(e=>isVid(e.rec)).rec.mid"); B.evaluate("delMsgs([%r])" % vmid)
    weg = B.evaluate("bigGet('v',%r).then(x=>x===null)" % vmid); B.evaluate("flushSave()"); B.wait_for_timeout(300); reste = B.evaluate("tx('out','readonly',o=>o.count())")
    fremd = B.evaluate("partIn('FREMD234',{id:'AAAAAAAAAAAAAAAA',i:0,n:2,d:'AAAA',m:'{}'}).then(()=>!Object.keys(me.vin||{}).length)")
    kaputt = B.evaluate("""(async()=>{const f=%r,id='BBBBBBBBBBBBBBBB',m=JSON.stringify({t:'video/mp4',d:3,x:'A'.repeat(43)+'=',p:'data:image/jpeg;base64,/9j/AAAA'});
      await partIn(f,{id,i:0,n:1,d:'QUJD',m});const a=await vidJoin(f,id);return a===null&&!Object.keys(me.vin||{}).length&&await tx('out','readonly',o=>o.count())===%d})()""" % (ida, reste))
    pruef("N15.3", "Gelöschte Videos sind ganz weg, Fremde können keine Teile ablegen, veränderte Videos werden verworfen", weg and reste == 0 and fremd and kaputt, f"{weg} {reste} {fremd} {kaputt}")

    # ---------- N16 „schreibt gerade …“ ----------
    tipp = "(()=>{$('text').value='Hallo';open.typAt=0;$('text').dispatchEvent(new Event('input',{bubbles:true}))})()"
    sag(B, "Bin da"); warte(A, "$('msgs').innerText.includes('Bin da')"); A.wait_for_timeout(6000); n0 = len(NETZ); A.evaluate(tipp); A.wait_for_timeout(2500)
    aus = not [x for x in NETZ[n0:] if x[0] == "A" and x[1].endswith("/inbox_put2")]
    A.evaluate("me.typing=true;save()"); sag(B, "Noch da"); warte(A, "$('msgs').innerText.includes('Noch da')"); A.evaluate(tipp); B.wait_for_timeout(7000); einseitig = not B.is_visible("#ptyp")
    B.evaluate("me.typing=true;save()"); A.evaluate(tipp); beide = warte(B, "!$('ptyp').hidden", 12); endet = warte(B, "$('ptyp').hidden", 20)
    pruef("N16.1", "„Schreibt gerade“ ist von Anfang an aus, klappt nur, wenn es beide einschalten, und verschwindet von allein", aus and einseitig and beide and endet, f"{aus} {einseitig} {beide} {endet}")
    A.fill("#text", "")

    # ---------- N17 Umfragen und Admins ----------
    for X, ix in ((A, ida), (B, idb)):
        X.evaluate("home()"); X.evaluate("addContact(%r)" % idg); G.evaluate("home()"); G.evaluate("addContact(%r)" % ix); gegenseitig_pruefen(X, G, ix, idg)
        warte(X, "!!(me.vby||{})[%r]" % idg); warte(G, "!!(me.vby||{})[%r]" % ix)
    A.evaluate("home()"); gid = A.evaluate("""(async()=>{const g=randomId();me.groups={...me.groups,[g]:{name:'Verein',members:[me.id,%r,%r]}};save();await chat(g);await post(open,'Gruppe „Verein“ erstellt');return g})()""" % (idb, idg))
    for X in (B, G): warte(X, "!!(me.groups||{})[%r]" % gid); X.evaluate("home()"); X.evaluate("chat(%r)" % gid); X.wait_for_timeout(1200)
    A.evaluate("$('pmpoll').onclick()"); A.fill("#pollq", "Wann treffen wir uns?"); A.fill("#pollopts input:nth-child(1)", "Freitag"); A.fill("#pollopts input:nth-child(2)", "Samstag"); A.click("#pollform .main")
    for X in (B, G): warte(X, "!!document.querySelector('#msgs .pollb')")
    B.evaluate("document.querySelectorAll('#msgs .pollopt')[1].click()"); G.evaluate("document.querySelectorAll('#msgs .pollopt')[1].click()"); B.wait_for_timeout(3000); B.evaluate("document.querySelectorAll('#msgs .pollopt')[0].click()")
    stimmen = "(()=>{const r=[...open.bubbles.values()].find(e=>pollOf(e.rec.text)).rec;return [0,1].map(n=>Object.entries(r.votes||{}).filter(([,x])=>x.v.includes(n)).map(([i])=>i).sort().join()).join('|')})()"
    soll = idb + "|" + idg; alle = all(warte(X, "%s===%r" % (stimmen, soll), 30) for X in (A, B, G))
    pu = A.evaluate("[...open.bubbles.values()].find(e=>pollOf(e.rec.text)).rec.u")
    G.evaluate("send(open.peers[0],groupHead(%r,randomId())+REACT+JSON.stringify({id:%r,e:VOTE,w:%r,v:[0,1]}),true)" % (gid, pu, ida)); A.wait_for_timeout(7000)
    pruef("N17.1", "Umfrage: Alle sehen dieselben Stimmen, umentscheiden geht, doppelt abstimmen nicht", alle and A.evaluate("%s===%r" % (stimmen, soll)), A.evaluate(stimmen))

    ag = "(me.groups||{})[%r]" % gid
    G.evaluate("(async()=>{const g=me.groups[%r];gChange(%r,{d:'Gekapert'});await announce(%r,g.members,'Beschreibung geändert')})()" % (gid, gid, gid)); A.wait_for_timeout(8000)
    kein = A.evaluate(ag + ".d!=='Gekapert'") and B.evaluate(ag + ".d!=='Gekapert'")
    A.evaluate("setAdmin(%r,true)" % idb); admin = all(warte(X, "isAdm(%s,%r)" % (ag, idb)) for X in (B, G))
    B.evaluate("(async()=>{const g=me.groups[%r];gChange(%r,{d:'Treff am See'});await announce(%r,g.members,'Beschreibung geändert')})()" % (gid, gid, gid)); darf = all(warte(X, ag + ".d==='Treff am See'") for X in (A, G))
    B.evaluate("window.ALT=JSON.stringify(%s)" % ag); A.evaluate("setAdmin(%r,false)" % idb); entzogen = all(warte(X, "!isAdm(%s,%r)" % (ag, idb)) for X in (B, G))
    # B hat seine App verändert, hält sich weiter für Admin und will G rauswerfen
    B.evaluate("(async()=>{const g=JSON.parse(ALT);me.groups={...me.groups,[%r]:{...g,members:g.members.filter(x=>x!==%r),w:[g.w[0],g.w[1]+9]}};await announce(%r,[%r,%r],'Mitglieder geändert')})()" % (gid, idg, gid, ida, idg)); A.wait_for_timeout(9000)
    pruef("N17.2", "Nur der Ersteller ernennt Admins; Admins dürfen ändern, andere und ehemalige Admins nicht",
          kein and admin and darf and entzogen and A.evaluate(ag + ".members.length===3") and G.evaluate("!!%s&&%s.members.length===3" % (ag, ag)), f"{kein} {admin} {darf} {entzogen}")

    # ---------- N18 Kontakt oder Server mit veränderter App ----------
    X1 = "<img src=x onerror=PWN=1><svg onload=PWN=1>"; J = json.dumps
    A.evaluate("home()"); A.evaluate("chat(%r)" % idb); B.evaluate("home()"); B.evaluate("chat(%r)" % ida); A.wait_for_timeout(1500); A.evaluate("window.PWN=0;0")
    roh = lambda f: B.evaluate("(f)=>send(open.peers[0],f,false,{u:randomId(),s:Date.now()})", f)
    for f in (X1, "\x00card:" + J({"i": ida, "n": X1}), "\x00img:data:image/jpeg;base64,/9j/\" onerror=PWN=1 x=\"", "\x00img:javascript:PWN=1", "\x00voice:data:audio/wav;base64,\"><img src=x onerror=PWN=1>",
              "\x00once:" + J({"p": "data:text/html," + X1}), "\x00reply:" + J({"id": "x", "t": X1, "w": ida}) + "\n" + X1, "\x00profile:" + J({"n": X1, "p": "data:image/svg+xml," + X1}),
              "📊 Umfrage\n" + X1 + "\n• " + X1 + "\n• b", "\x00video:" + J({"t": "video/mp4", "d": 1, "x": "A" * 43 + "=", "p": X1}), "https://a.b/\"onclick=PWN=1// https://[::1 http://%zz",
              "\x00react:" + J({"id": "__proto__", "e": "👍"}), "\x00react:null", "\x00rcpt:" + J({"k": "r", "u": ["__proto__", None, 5]}), "\x00group:null\nhallo", "\x00group:5\nhallo",
              "\x00group:" + J({"g": "AAAAAAAAAAAAAAAA", "n": X1, "m": [idb, ida], "d": X1, "a": [X1, "__proto__"], "w": ["a", {}], "p": X1, "u": True}) + "\n" + X1, "\x00ttl:-1\nx", "\x00react:" + J({"id": "A" * 16, "e": "▶", "i": 0, "n": 12, "d": "!!", "m": X1}), "\x00unbekannt:" + X1, "\x00"): roh(f)
    roh("ENDE-N18"); da = warte(A, "$('msgs').innerText.includes('ENDE-N18')", 90); A.evaluate("info(true)"); A.wait_for_timeout(500); A.evaluate("home()"); A.evaluate("tab('contacts')"); A.evaluate("tab('chats')"); A.wait_for_timeout(500)
    pruef("N18.1", "Eingeschleuster Code in Text, Name, Karte, Bild, Umfrage, Video, Gruppe läuft nie, und kaputte Nachrichten halten nichts auf",
          da and A.evaluate("window.PWN===0&&!document.querySelector('#msgs [onerror],#msgs [onload],#msgs [onclick]')&&Object.keys(Object.prototype).length===0"))
    A.evaluate("chat(%r)" % idb); roh2 = "send(open.peers[0],%r,true,{u:randomId(),s:Date.now()-3*864e5+60000})"
    B.evaluate("send(open.peers[0],'Wir treffen uns um 8',false,{u:'CCCCCCCCCCCCCCCC',s:Date.now()})"); warte(A, "$('msgs').innerText.includes('um 8')"); A.wait_for_timeout(6000)
    A.evaluate("(async()=>{const r=await getMsg(%r);r.at=r.rx=Date.now()-3*864e5;await putMsg(r);me.drain=Date.now()-60000})()" % (idb + ":CCCCCCCCCCCCCCCC"))
    B.evaluate("send(open.peers[0],REACT+JSON.stringify({id:'CCCCCCCCCCCCCCCC',e:EDIT,n:'Nie gesagt'}),true,{u:randomId(),s:Date.now()-3*864e5+60000})"); A.wait_for_timeout(8000)
    pruef("N18.2", "Mit gefälschter Uhrzeit lässt sich eine Nachricht nach Tagen nicht mehr ändern", A.evaluate("getMsg(%r).then(r=>r.text==='Wir treffen uns um 8')" % (idb + ":CCCCCCCCCCCCCCCC")))
    v = "#v=" + "A" * 22 + "." + "B" * 43
    nein = A.evaluate("(async()=>{const o=[];for(const p of [location.origin+location.pathname,location.origin+'/x/',%r,%r])o.push(await openLink(p+%r).then(()=>'offen').catch(e=>/anderen Weg/.test(e.message)?'nein':e.message));return o})()" % ("https://onemessagesecretmain.github.io/", "https://onemessagesecretmain.github.io/?a=1", v))
    pruef("N18.3", "Prüf-Links aus dem Chat werden immer abgelehnt, auch über den kurzen Link", nein == ["nein"] * 4, str(nein))
    import struct
    bild = bytearray(base64.b64decode(A.evaluate("(()=>{const c=document.createElement('canvas');c.width=c.height=64;return c.toDataURL('image/jpeg').split(',')[1]})()"))); i = bild.index(b"\xff\xc0"); gut = base64.b64encode(bytes(bild)).decode()
    bild[i + 5:i + 9] = struct.pack(">HH", 16000, 16000); bombe = base64.b64encode(bytes(bild)).decode()
    roh("\x00img:data:image/jpeg;base64," + bombe); roh("\x00img:data:image/jpeg;base64," + gut); roh("https://a.b/" + "." * 300000 + "a"); roh("ENDE-BILD"); da = warte(A, "$('msgs').innerText.includes('ENDE-BILD')", 60)
    pruef("N18.4", "Winziges Bild mit riesigen Maßen wird nicht gezeichnet, normale Bilder schon; überlange Texte werden gekürzt",
          da and A.evaluate("![...document.querySelectorAll('#msgs img')].some(x=>x.naturalWidth>4096)&&$('msgs').innerText.includes('Foto lässt sich nicht anzeigen')&&[...document.querySelectorAll('#msgs .msg.pic img')].some(x=>x.naturalWidth===64)&&[...open.bubbles.values()].every(e=>e.rec.text.startsWith('\\u0000')||e.rec.text.length<8100)"))
    import random; random.seed(3); muell = [None, [], {}, "", X1, 0, -1, True, [None], [{}], [{"id": 1}], [{"id": "a", "env": X1}], [{"id": 1, "env": "A" * 2856}], {"ik": X1, "sk": X1, "k": X1, "s": X1}, {"pk": X1, "sig": X1}, [{"id": n, "env": None} for n in range(50)]]
    # Böser Server B: antwortet richtig verschlüsselt, aber mit Unsinn und Angriffen.
    CORS = {"Access-Control-Allow-Origin": f"http://localhost:{PORT}"}
    def boese(r, inhalt, antwort):
        if random.random() < .35: body = antwort(random.choice([400, 401, 404, 500, 503]), J({"message": X1 + " Anmeldung fehlgeschlagen"}))
        else: body = antwort(200, J(random.choice(muell)))
        r.fulfill(status=200, headers=CORS, content_type="application/octet-stream", body=body); return True
    EINGRIFF["A"] = boese
    for _ in range(4):
        for e in ("home()", "chat(%r).catch(()=>0)" % idb, "post(open,'Im Sturm').catch(()=>0)", "addContact('ABCD2345').catch(()=>0)", "poll()", "pqReady().catch(()=>0)", "keysUp().catch(()=>0)", "touch(true)"): A.evaluate("()=>{%s}" % e); A.wait_for_timeout(300)
    A.wait_for_timeout(3000); heil = A.evaluate("window.PWN===0&&!!me.verified[%r]&&!!me.contacts[%r]&&me.id===%r" % (idb, idb, ida)); EINGRIFF.pop("A")
    A.evaluate("$('gone').hidden=true;home()"); A.evaluate("chat(%r)" % idb); A.wait_for_timeout(3000); sag(A, "Nach dem Sturm"); weiter = warte(B, "$('msgs').innerText.includes('Nach dem Sturm')", 40)
    A.evaluate("$('gone').hidden=false;$('gonego').click()"); A.wait_for_timeout(400); fragt = A.is_visible("#cfin"); A.click("#cfno"); A.evaluate("$('gone').hidden=true")
    pruef("N18.5", "Ein bösartiger Server kann die App nicht übernehmen, keine Schlüssel austauschen und nichts ohne Rückfrage löschen; danach geht alles normal weiter", heil and weiter and fragt and A.evaluate("!!localStorage.getItem(STORE)"), f"{heil} {weiter} {fragt}")

    # ---------- N9 Nur der eigene Server ----------
    fremd = [x[1] for x in NETZ if not (x[1].startswith(SERVER) or x[1].startswith(f"http://localhost:{PORT}") or x[1].startswith("data:") or x[1].startswith("blob:"))]
    pruef("N9.1", "Die App hat während des ganzen Tests keine andere Adresse kontaktiert (kein Tracking, keine Werbung)", not fremd, ", ".join(sorted(set(fremd)))[:200])
    blockiert = A.evaluate("""new Promise(r=>{let v=false;document.addEventListener('securitypolicyviolation',e=>{if(/example\\.org/.test(e.blockedURI))v=true},{once:true});
      fetch('https://example.org/x').then(()=>r(false)).catch(()=>setTimeout(()=>r(v),300))})""")
    pruef("N9.2", "Die Sicherheitsregel der Seite (CSP) blockiert Verbindungen zu fremden Adressen", blockiert)

    # ---------- N19 Name beim Anlegen, Anfrage, Bestätigungen ----------
    _, P = browser(b, "P"); P.goto(URL); P.click("#start"); P.fill("#newname", "Support"); P.click("#sugo"); P.wait_for_timeout(700)
    nein = not P.is_visible("#home") and "reserviert" in P.inner_text("#error")
    P.fill("#newname", "Pia"); P.click("#sugo"); P.fill("#pin1", PW); P.fill("#pin2", PW); P.click("#create .main"); P.wait_for_selector("#home:not([hidden])", timeout=90000); idp = P.evaluate("me.id")
    hallo = P.inner_text("#wtitle"); P.click("#wgo"); P.click("#s14in .gr151 >> nth=0"); P.click("#s14go"); P.click("#rgx16")
    P.evaluate("addContact(%r)" % ida); P.evaluate("chat(%r)" % ida); P.wait_for_timeout(800); sag(P, "Hi, hier ist Pia")
    warte(A, "!!(me.pending||{})[%r]" % idp); A.evaluate("home()"); A.evaluate("chat(%r)" % idp); A.wait_for_timeout(900)
    vor = A.is_visible("#reqok") and A.is_visible("#reqblock") and not A.is_visible("#send") and not A.is_visible("#vbar") and not A.is_visible("#firstbar")
    nix = not A.evaluate("!!((me.profiles||{})[%r]||{}).n" % idp)
    pruef("N19.1", "Name beim Anlegen geht, gesperrte Namen nicht, und vor dem Bestätigen erfährt ihn niemand. Eine Anfrage zeigt nur Annehmen und Blockieren", nein and hallo == "Hallo Pia" and vor and nix, f"{nein} {hallo} {vor} {nix}")
    A.click("#reqok"); A.wait_for_timeout(500); haken = A.evaluate("$('toast').classList.contains('ok')")
    P.evaluate("home()"); P.evaluate("tab('settings')"); P.evaluate("page('security')")
    P.evaluate("(()=>{const x=document.querySelector('[data-sel=lockAfter]');x.value='-1';x.onchange()})()"); P.wait_for_timeout(400)
    fragt = P.is_visible("#pwf17"); P.evaluate("fensterZu14()"); P.wait_for_timeout(300); bleibt = P.evaluate("setting('lockAfter')") != "-1" and P.evaluate("document.querySelector('[data-sel=lockAfter]').value") != "-1"
    P.evaluate("page('konto')"); P.fill("#pwold", PW) if P.is_visible("#pwold") else P.evaluate("$('pwold').value=%r" % PW)
    P.evaluate("$('pw1').value='neues-Passwort-7';$('pw2').value='neues-Passwort-7';$('pwform').requestSubmit()"); P.wait_for_timeout(600); P.click("#cfok")
    neu = warte(P, "$('toast').classList.contains('ok')&&$('toast').innerText.includes('Passwort geändert')", 20)
    pruef("N19.2", "Wichtige Änderungen fragen vorher nach und zeigen danach einen Haken", haken and fragt and bleibt and neu, f"{haken} {fragt} {bleibt} {neu}")
    P.evaluate("lock()"); P.wait_for_timeout(1500); P.fill("#pin", PW); P.click("#unlock .main"); P.wait_for_timeout(3000); alt = P.is_visible("#lock")
    P.fill("#pin", "neues-Passwort-7"); P.click("#unlock .main"); P.wait_for_selector("#home:not([hidden])", timeout=60000)
    pruef("N19.3", "Nach dem Ändern öffnet nur noch das neue Passwort", alt)

    # ---------- N20 Sicherung der ID ----------
    P.evaluate("chat(%r)" % ida); A.evaluate("chat(%r)" % idp); P.wait_for_timeout(800); gegenseitig_pruefen(A, P, ida, idp)
    warte(A, "trustLoose(%r)" % idp); warte(P, "trustLoose(%r)" % ida); P.evaluate("chat(%r)" % ida); P.wait_for_timeout(800); sag(P, "GEHEIM-vor-der-Sicherung"); warte(A, "chatMsgs(%r).then(l=>l.some(r=>r.text.includes('GEHEIM-vor')))" % idp)
    P.evaluate("home()"); P.evaluate("tab('settings')"); P.evaluate("page('sichern')"); P.wait_for_timeout(300)
    P.fill("#savepw", PW); P.click("#saveform .main"); P.wait_for_timeout(3000); ohne = not P.is_visible("#savecode")
    P.fill("#savepw", "neues-Passwort-7"); P.click("#saveform .main"); warte(P, "!$('saveready').hidden"); code = P.inner_text("#savecode")
    datei = base64.b64decode(P.evaluate("saveBlob.arrayBuffer().then(b=>{const u=new Uint8Array(b);let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode(...u.subarray(i,i+8192));return btoa(s)})"))
    drin = P.evaluate("""async c=>{const u=new Uint8Array(await saveBlob.arrayBuffer());const t=dec.decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:u.slice(23,35),additionalData:enc.encode('OMSAVE1')},await saveKey(c,u.slice(7,23)),u.slice(35)));
      const s=JSON.parse(JSON.parse(t).store),sch=OMC.sha256(new Uint8Array([...enc.encode('onemessage-vault-v1|'),...un64(b64(PK))]));const inn=JSON.parse(dec.decode(OMC.xchacha20poly1305(sch,un64(s.vault.n),VAAD).decrypt(un64(s.vault.c))));return [Object.keys(inn).concat(Object.keys(s)),t.includes('GEHEIM-vor')||JSON.stringify(inn).includes('GEHEIM-vor')]}""", code)
    pruef("N20.1", "Die Sicherung braucht das Passwort, verrät von außen nichts und enthält weder Chats noch laufende Sitzungen",
          ohne and len(code) == 19 and ida.encode() not in datei and idp.encode() not in datei and (len(datei) - 51) % 65536 == 0 and "contacts" in drin[0] and not {"sess", "q", "panic", "drafts", "reacts"} & set(drin[0]) and not drin[1], f"{ohne} {len(datei)} {drin[1]}")
    # Danach weiter benutzt: viele Anmeldungen später und mit neuem Quanten-Schlüssel
    tip = P.evaluate("(async()=>{const c=me.chain;c.idx-=150;save();return chainAt(c,c.idx)})()"); ST.db("update public.users set chain_tip=%s where id=%s", tip, P.evaluate("mySid"))
    P.evaluate("(async()=>{me.pq.at=0;await pqReady();await shareProfile(await pair(%r))})()" % ida); P.wait_for_timeout(1500)
    pfad = os.path.join(WEB, "..", f"om_sicherung_{os.getpid()}.onemessage"); open(pfad, "wb").write(datei)
    def holen(s, c):
        s.goto(URL); s.wait_for_timeout(600); s.evaluate("$('movein').onclick()"); s.click("#mvweg"); s.set_input_files("#mvfile", pfad); s.fill("#mvcode", c); s.click("#mvgo"); s.wait_for_timeout(3500)
    _, Q = browser(b, "Q"); holen(Q, "AAAA-AAAA-AAAA-AAAA"); falsch = "passt nicht" in Q.inner_text("#error") and Q.evaluate("!localStorage.getItem(STORE)")
    Q.fill("#mvcode", code); Q.click("#mvgo"); Q.wait_for_timeout(3500); Q.fill("#pin", "neues-Passwort-7"); Q.click("#unlock .main"); Q.wait_for_selector("#home:not([hidden])", timeout=60000)
    da = warte(Q, "!me.rs&&!me.heal", 90)
    pruef("N20.2", "Ohne richtigen Code geht nichts. Mit Datei, Code und Passwort sind ID, Name, Kontakte und Verifizierungen wieder da",
          falsch and da and Q.evaluate("me.id") == idp and Q.evaluate("me.profile.n") == "Pia" and Q.evaluate("trustLoose(%r)" % ida), f"{falsch} {da}")
    A.evaluate("chat(%r)" % idp); A.wait_for_timeout(1500); sag(A, "An das neue Gerät"); hin = warte(Q, "chatMsgs(%r).then(l=>l.some(r=>r.text==='An das neue Gerät'))" % ida)
    Q.evaluate("chat(%r)" % ida); Q.wait_for_timeout(800); sag(Q, "Vom neuen Gerät"); her = warte(A, "chatMsgs(%r).then(l=>l.some(r=>r.text==='Vom neuen Gerät'))" % idp)
    raus = "Anmeldung" in P.evaluate("api('inbox_take',auth()).then(()=>'geht noch',e=>e.message)")
    pruef("N20.3", "Danach schreiben beide normal weiter, ohne neue Verifizierung, und das alte Gerät ist abgemeldet", hin and her and raus and A.evaluate("trustLoose(%r)" % idp), f"{hin} {her} {raus}")
    P.evaluate("home();me.newDevWarn=true;api('inbox_take',auth()).catch(()=>{})"); ng = warte(P, "$('fen14').innerText.includes('auf einem neuen Gerät')", 60); P.locator("#fen14 .nkz16").click(); P.evaluate("api('inbox_take',auth()).catch(()=>{})"); P.wait_for_timeout(9000); ng2 = P.evaluate("$('fen14').hidden")
    Q.evaluate("me.newDevWarn=true;goneCheck()"); Q.wait_for_timeout(6000); ng3 = Q.evaluate("$('fen14').hidden&&!me.ngAt")
    pruef("N20.5", "Warnung bei neuem Gerät: Das alte Gerät meldet, dass die ID woanders geöffnet wurde, aber nur einmal. Das neue Gerät meldet nichts", ng and ng2 and ng3, f"{ng} {ng2} {ng3}")
    _, R = browser(b, "R"); holen(R, code); R.fill("#pin", "neues-Passwort-7"); R.click("#unlock .main"); R.wait_for_selector("#home:not([hidden])", timeout=60000)
    # Version 1.1: Das Durchprobieren der alten Kette stößt an die echte Anmelde-Grenze (60 in 10 Minuten pro Adresse).
    # Wie im echten Leben später aus einem anderen Netz weiter: neue Test-Adresse für R.
    warte(R, "!authP", 120); IPS["R"] = "10.11.1.99"
    R.evaluate("(()=>{me.rs.j=129;reauth().catch(()=>{})})()"); tot = warte(R, "!!(me.rs&&me.rs.dead)", 40)
    qok = Q.evaluate("api('inbox_take',auth()).then(()=>true,e=>e.message)")
    pruef("N20.4", "Dieselbe Sicherung ein zweites Mal: Sie wird abgelehnt und stört das neue Gerät nicht", tot and qok is True, f"{tot} {qok} {R.evaluate('JSON.stringify(me.rs||null)')[:200]}")
    os.remove(pfad)

    # ---------- N21 Sprache ----------
    _, E = browser(b, "E"); E.goto(URL); E.wait_for_timeout(500); de = E.evaluate("document.documentElement.lang") == "de" and "Los geht" in E.inner_text("#start")
    E.click("#langbtn"); E.wait_for_timeout(1500); en = E.inner_text("#start"); E.evaluate("1;0")
    E.click("#start"); E.fill("#newname", "Kopieren"); E.is_visible("#sugo") and E.click("#sugo"); E.fill("#pin1", PW); E.fill("#pin2", PW); E.click("#create .main"); E.wait_for_selector("#home:not([hidden])", timeout=90000); E.click("#wgo"); ide = E.evaluate("me.id")
    E.evaluate("addContact(%r)" % ida); E.evaluate("chat(%r)" % ida); E.wait_for_timeout(800); sag(E, "Noch keine Chats"); E.wait_for_timeout(600)
    eigen = any("Noch keine Chats" in x for x in blasen(E)) and E.evaluate("me.profile.n") == "Kopieren"
    rest = E.evaluate("""()=>{const r=[];const w=document.createTreeWalker(document.body,4,n=>/^(SCRIPT|STYLE)$/.test(n.parentNode.nodeName)||n.parentNode.closest('#msgs')?2:1);for(let n;n=w.nextNode();){const t=n.data.trim();if(/[äöüß]|\b(und|der|die|das|nicht|ist|dein|mit)\b/.test(t))r.push(t.slice(0,60))}return r}""")
    pruef("N21.1", "Deutsch ist Standard. Auf Englisch ist die ganze App englisch, Nachrichten und Namen bleiben unverändert", de and "go" in en and eigen and not rest, f"{de} {en} {eigen} {rest[:5]}")

    # ---------- N22 Face ID, Touch ID, Fingerabdruck ----------
    cF, F = browser(b, "F"); cdp = cF.new_cdp_session(F); cdp.send("WebAuthn.enable")
    au = cdp.send("WebAuthn.addVirtualAuthenticator", {"options": {"protocol": "ctap2", "ctap2Version": "ctap2_1", "transport": "internal", "hasResidentKey": True, "hasUserVerification": True, "hasPrf": True, "isUserVerified": True, "automaticPresenceSimulation": True}})["authenticatorId"]
    idf = anlegen(F); F.evaluate("tab('settings')"); F.evaluate("page('security')"); F.wait_for_timeout(800); F.click("#biorow")
    F.fill("#biopw", "falsch-falsch"); F.click("#bioform .main"); F.wait_for_timeout(3000); ohne = F.evaluate("!me.bio") and not F.is_visible("#confirm")
    F.fill("#biopw", PW); F.click("#bioform .main"); F.wait_for_selector("#confirm:not([hidden])", timeout=20000); F.click("#cfok"); F.wait_for_timeout(1500)
    if F.is_visible("#confirm"): F.click("#cfok")
    an = warte(F, "!!me.bio", 10) and F.evaluate("picking===0"); roh_f = F.evaluate("localStorage.getItem(STORE)")
    F.evaluate("lock()"); F.wait_for_timeout(1500); F.click("#biobtn"); F.wait_for_selector("#home:not([hidden])", timeout=20000); auf = F.evaluate("me.id") == idf
    pruef("N22.1", "Einschalten braucht das Passwort. Danach öffnet die Gesichts- oder Fingerprüfung die App, gespeichert ist nur ein verschlüsselter Umschlag", ohne and an and auf and '"jwk"' not in roh_f, f"{ohne} {an} {auf}")
    F.evaluate("lock()"); F.wait_for_timeout(1500); cdp.send("WebAuthn.setUserVerified", {"authenticatorId": au, "isUserVerified": False}); F.click("#biobtn"); F.wait_for_timeout(2500); zu1 = F.is_visible("#lock")
    cdp.send("WebAuthn.setUserVerified", {"authenticatorId": au, "isUserVerified": True})
    F.evaluate("me.bio={...me.bio,box:me.bio.box.replace(/^.{6}/,'AAAAAA')};save()"); F.reload(); F.wait_for_timeout(1200); F.click("#biobtn"); F.wait_for_timeout(2500); zu2 = F.is_visible("#lock")
    F.fill("#pin", PW); F.click("#unlock .main"); F.wait_for_selector("#home:not([hidden])", timeout=60000)
    weg = F.evaluate("(async()=>{const c=newCode(16);await makeBackup(c);return SAVE_OFF.has('bio')})()")
    pruef("N22.2", "Abgelehnte Verifizierung oder veränderter Umschlag: Die App bleibt zu, das Passwort geht weiter. In die Sicherung kommt der Umschlag nicht", zu1 and zu2 and weg, f"{zu1} {zu2} {weg}")

    # ---------- N26 Version 1.1: Server A und B ----------
    sids = [r[0] for r in db("select id from public.users")]
    groessen_ok = {7 + 32 + 16 + n for n in (1024, 4096, 16384, 65536, 262144)}
    pruef("N26.1", "Server A bekommt von der App nur verschlüsselte, gepolsterte Bytes: keine ID, kein Server-Code, keine Funktion, feste Größen",
          ROH and not any(x.encode() in r for _, r in ROH for x in [ida, idb, "inbox_put2", "p_env", "p_token"] + sids)
          and all(len(r) in groessen_ok or (len(r) - 55) % 262144 == 0 for _, r in ROH), f"{len(ROH)} Anfragen")
    pruef("N26.2", "Server B hat während des ganzen Tests keine einzige Geräte-Adresse gesehen (nicht in Kopfzeilen, nicht im Inhalt)",
          IPS and not any(ip in json.dumps(k) or ip.encode() in bd for _, k, bd in testserver.LOG for ip in IPS.values()), str(IPS))
    pruef("N26.3", "IP-Prüfung beim Start: läuft automatisch, und bei richtiger Einrichtung erscheint keine Warnung",
          any(x[1].endswith("/gateway/herkunft") for x in NETZ) and A.evaluate("ipChecked&&!document.getElementById('ipwarn')"))
    def leck(r, inhalt, antwort):
        if inhalt.get("f") != "@herkunft": return False
        r.fulfill(status=200, content_type="application/octet-stream", body=antwort(200, J({"seen": ["10.11.0.99"]})),
                  headers={"Access-Control-Allow-Origin": f"http://localhost:{PORT}", "Access-Control-Expose-Headers": "x-om-du", "x-om-du": "10.11.0.99"})
        return True
    EINGRIFF["W"] = leck
    _, W = browser(b, "W"); anlegen(W); warnt = warte(W, "!!document.getElementById('ipwarn')&&document.getElementById('ipwarn').innerText.includes('IP-Adresse')", 20)
    pruef("N26.4", "Ist Server A falsch eingerichtet (Server B sieht die echte IP), zeigt die App sofort eine dauerhafte Warnung", warnt)
    W.context.close(); EINGRIFF.pop("W")
    B.evaluate("home()"); B.wait_for_timeout(2000); n0 = len(NETZ); r0 = sum(1 for x in ROH if x[0] == "B"); t0 = time.time()
    B.wait_for_timeout(60000)
    dauer = time.time() - t0; abrufe = sum(1 for x in NETZ[n0:] if x[0] == "B" and x[1].endswith("/inbox_take")); alle = sum(1 for x in ROH if x[0] == "B") - r0
    pro_stunde = round(alle * 3600 / dauer)
    HINWEISE.append(f"Gratis-Grenzen: Eine offene, ruhige App macht {alle} Anfragen in {round(dauer)} s, also etwa {pro_stunde} pro Stunde "
                    f"(davon {abrufe} Abrufe). Cloudflare: 100.000 pro Tag; Supabase: 500.000 Aufrufe pro Monat = etwa 16.600 pro Tag "
                    f"-> etwa {16600 // max(pro_stunde, 1)} Stunden offene App pro Tag für alle zusammen.")
    pruef("N26.5", "Wartende Abfrage: eine ruhige App fragt höchstens 8-mal pro Minute ab (ohne Warten etwa 20-mal) und bleibt unter 600 Anfragen pro Stunde",
          abrufe <= 8 and pro_stunde <= 600, f"{abrufe} Abrufe, {alle} Anfragen, {pro_stunde}/h")
    A.evaluate("home()"); A.evaluate("chat(%r)" % idb); A.wait_for_timeout(1500)
    B.evaluate("chat(%r)" % ida); B.wait_for_timeout(4000); t0 = time.time(); sag(A, "Schnell da?"); schnell = warte(B, "$('msgs').innerText.includes('Schnell da?')", 15); dt = time.time() - t0
    pruef("N26.6", "Trotz Warten beim Server kommen Nachrichten schnell an (unter 5 Sekunden)", schnell and dt < 5, f"{dt:.1f} s")

    # ---------- N27 Version 1.1: Signaturschlüssel in der Sicherheitsnummer ----------
    tausch = A.evaluate("""(async()=>{const sid=await serverId(%r),k0=JSON.stringify(me.olmc[%r]);
      const a=await keyInfo(%r,sid),qa=await keyFp(keyStrOf(%r,me.olmc[%r]));
      me.olmc={...me.olmc,[%r]:{...me.olmc[%r],sk:acct.signing_key()}};   // Server hätte einen fremden Signaturschlüssel untergeschoben
      const b=await keyInfo(%r,sid),qb=await keyFp(keyStrOf(%r,me.olmc[%r]));
      me.olmc={...me.olmc,[%r]:JSON.parse(k0)};
      return a.fp!==b.fp&&a.inn!==b.inn&&a.out!==b.out&&qa!==qb})()""" % ((idb,) * 11))
    pruef("N27.1", "Tauscht der Server nur den Signaturschlüssel aus (für Einmal- und Quanten-Schlüssel), ändern sich Sicherheitsnummer, Prüfcodes und QR-Fingerabdruck: das fällt beim Verifizieren auf", tausch)
    beide = A.evaluate("keyInfo(%r,null).then(k=>k.fp)" % idb) == B.evaluate("keyInfo(%r,null).then(k=>k.fp)" % ida)
    pruef("N27.2", "Die Sicherheitsnummer ist auf beiden Geräten gleich (mit Signaturschlüssel)", beide)
    alt = B.evaluate("(async()=>{me.fpv=1;me.verified={...me.verified,XXXXXXXX:'alt'};save();clearTimeout(timer);await poll();return me.fpv===2&&!me.verified.XXXXXXXX})()")
    pruef("N27.3", "Beim ersten Start von 1.1 werden alte Verifizierungen (ohne Signaturschlüssel) einmal zurückgesetzt, mit Hinweis statt falschem Alarm", alt)

    # ---------- N28 Version 1.1.1: fest eingetragener Kundendienst-Fingerabdruck ----------
    # B spielt den Kundendienst: Der Wert, den B unter „Kundendienst-Fingerabdruck“ sieht, wird bei A eingetragen.
    fp_b = B.evaluate("""(async()=>{SUPPORT_IDS.push(me.id);page('konto');await sleep(600);const t=$('supfp').textContent,f=await keyFp(myKeyStr());SUPPORT_IDS.pop();return t===f?t:'ungleich:'+t+'/'+f})()""")
    pin = A.evaluate("""(async(id,fp)=>{const v0={...me.verified},b0={...me.vby};SUPPORT_IDS.push(id);
      const probe=async w=>{SUPPORT_FPS[id]=w;delete me.verified[id];delete me.vby[id];await supportPin(open);return (me.verified||{})[id]===open.keys[id].fp&&(me.vby||{})[id]===open.keys[id].fp};
      home();await chat(id);await sleep(800);const echt=await probe(fp),falsch=await probe('AAAAAAAAAAAAAAAA');
      SUPPORT_IDS.pop();delete SUPPORT_FPS[id];me.verified=v0;me.vby=b0;save();return [echt,falsch]})""" + "(%r,%r)" % (idb, fp_b))
    pruef("N28.1", "Support-Fingerabdruck: Der Wert aus dem Support-Konto macht den Support beim Kunden automatisch verifiziert, ein falscher Wert nicht",
          len(fp_b) == 16 and pin == [True, False], f"{fp_b} {pin}")
    pruef("N28.2", "In der App steht genau der echte Support mit Fingerabdruck",
          A.evaluate("JSON.stringify(SUPPORT_IDS)+JSON.stringify(SUPPORT_FPS)") == '["Q4WUC23W"]{"Q4WUC23W":"yre5Yy4JD4OkM_G-"}')

    # ---------- N23 Sprachnachricht mit Gedrückthalten ----------
    A.evaluate("home()"); A.evaluate("chat(%r)" % idb); A.wait_for_timeout(1200); A.evaluate("$('text').value=''"); A.wait_for_timeout(300)
    A.evaluate("""()=>{const x=new AudioContext();navigator.mediaDevices.getUserMedia=async()=>{const o=x.createOscillator(),d=x.createMediaStreamDestination();o.connect(d);o.start();return d.stream}}""")
    q = A.locator("#mic").bounding_box(); mx, my = q["x"] + q["width"] / 2, q["y"] + q["height"] / 2; zahl = lambda: A.evaluate("chatMsgs(%r).then(l=>l.length)" % idb)
    def halten(ms): A.mouse.move(mx, my); A.mouse.down(); A.wait_for_timeout(ms)
    n0 = zahl(); halten(1500); A.mouse.up(); A.wait_for_timeout(3000); n1 = zahl()
    halten(1000); A.mouse.move(mx - 130, my, steps=6); A.wait_for_timeout(300); A.mouse.up(); A.wait_for_timeout(1500); n2 = zahl(); leer = A.evaluate("!recNow")
    halten(1000); A.mouse.move(mx, my - 90, steps=6); A.mouse.up(); A.wait_for_timeout(1500); n3 = zahl(); frei = A.is_visible("#recgo"); A.click("#recx"); A.wait_for_timeout(300)
    A.click("#mic"); A.wait_for_timeout(1200); n4 = zahl(); kurz = A.is_visible("#recgo"); A.click("#recx"); A.wait_for_timeout(300)
    pruef("N23.1", "Halten und Loslassen schickt genau eine Sprachnachricht, Wischen nach links verwirft sie, nach oben oder kurzes Tippen schickt nichts von allein",
          n1 == n0 + 1 and n2 == n3 == n4 == n1 and leer and frei and kurz and A.evaluate("!recNow"), f"{n0} {n1} {n2} {n3} {n4} {leer} {frei} {kurz}")

    # ---------- N29 Version 1.2: neues Aussehen, Info-Text, Foto-Raster ----------
    # N27.3 hat bei B alle Prüfungen zurückgesetzt: ohne Prüfung nimmt B (richtig so) keine weiteren Nachrichten an.
    B.evaluate("(async id=>{const k=await keyInfo(id,null);me.verified={...me.verified,[id]:k.fp};me.vby={...me.vby,[id]:k.fp};save()})(%r)" % ida)
    A.evaluate("home()"); B.evaluate("home()"); A.wait_for_timeout(600); A.click("#navme"); A.wait_for_timeout(300); A.click("#meedit"); A.fill("#myname", "Anna"); A.fill("#myinfo", "Nur abends da <b>x</b>")
    A.evaluate("""(async()=>{const c=document.createElement('canvas');c.width=1600;c.height=1200;const g=c.getContext('2d'),d=g.createImageData(1600,1200);for(let i=0;i<d.data.length;i++)d.data[i]=i%4===3?255:(i*7919+(i>>9)*31)%256;g.putImageData(d,0,0);
      const f=new DataTransfer();f.items.add(new File([await new Promise(r=>c.toBlob(r,'image/jpeg',.95))],'x.jpg',{type:'image/jpeg'}));$('picfile').files=f.files;await $('picfile').onchange()})()""")
    A.click("#namesave"); an = warte(B, "((me.profiles||{})[%r]||{}).i==='Nur abends da <b>x</b>'&&me.profiles[%r].n==='Anna'&&me.profiles[%r].p===''+me.profiles[%r].p" % ((ida,) * 4))
    B.evaluate("chat(%r)" % ida); B.wait_for_timeout(900); B.evaluate("info(true)"); B.wait_for_timeout(400)
    pruef("N29.1", "Info-Text: Name, Bild und Info kommen beim Kontakt an und werden nur als Text gezeigt; das verschickte Bild bleibt klein (höchstens 400 Punkte)",
          an and B.inner_text("#infotext") == "Nur abends da <b>x</b>" and not B.query_selector("#infotext b") and A.evaluate("(async()=>{const i=new Image;i.src=me.profile.p;await i.decode();return i.width<=400&&me.profile.p.length<60000})()") and B.evaluate("okPic(me.profiles[%r].p)" % ida))
    B.evaluate("info(false);home()")
    ur = B.evaluate("""(()=>{const q=me.profiles,o=me.pending;const t=(x,pend)=>{me.pending=pend?{ZZZZ2222:true}:{};me.profiles={};learnProfile('ZZZZ2222',x);return me.profiles.ZZZZ2222};
      const z=[t({n:'A',p:'',i:'x'.repeat(500)}).i.length,t({n:'A',p:'',i:'a\u202eb\u200bc'}).i,t({n:'A',p:'',i:'Offizieller Support'}).i,t({n:'A',p:'',i:'geheim'},true).i,t({n:'A',p:''}).i,t({n:'A',p:'',i:''}).n];me.profiles=q;me.pending=o;return JSON.stringify(z)})()""")
    pruef("N29.2", "Info-Text von fremden Geräten: gekürzt, ohne unsichtbare Zeichen, niemand gibt sich als Support aus, bei Anfragen gar nicht; alte Versionen ohne Info gehen weiter", ur == '[60,"abc",null,null,null,"A"]', ur)
    A.evaluate("chat(%r)" % idb); warte(A, "!$('send').hidden"); vor = B.evaluate("((me.unread||{})[%r]||0)" % ida)
    for x in ("Linie eins", "Linie zwei"): sag(A, x)
    d1 = warte(B, "((me.unread||{})[%r]||0)>=%d" % (ida, vor + 2)); d2 = A.evaluate("JSON.stringify([!!open&&open.id,$('send').hidden,$('vbar').hidden,$('error').textContent,[...document.querySelectorAll('#msgs .msg')].slice(-2).map(e=>e.innerText)])")
    B.evaluate("chat(%r)" % ida); d3 = warte(B, "!!document.querySelector('.neul')", 15); B.wait_for_timeout(500)
    lin = B.evaluate("(()=>{const l=document.querySelector('.neul');if(!l)return '';let e=l.nextElementSibling,n=0,t='';while(e){if(e.rec&&!e.rec.mine){n++;t=t||e.innerText}e=e.nextElementSibling}return n+'|'+t.split('\\n')[0]})()")
    B.evaluate("home()"); B.wait_for_timeout(500); B.evaluate("chat(%r)" % ida); B.wait_for_timeout(1500)
    pruef("N29.3", "Linie „Neue Nachrichten“ steht genau vor der ersten ungelesenen Nachricht und ist beim nächsten Öffnen weg", lin.startswith("%d|Linie eins" % (vor + 2)) and not B.query_selector(".neul"), f"{lin} {vor} {d1} {d3} {d2}")
    b0 = B.evaluate("document.querySelectorAll('#msgs .msg.pic').length")
    A.evaluate("""(async()=>{const d=new DataTransfer();for(const f of ['#c33','#3c3','#33c']){const c=document.createElement('canvas');c.width=400;c.height=300;const g=c.getContext('2d');g.fillStyle=f;g.fillRect(0,0,400,300);
      d.items.add(new File([await new Promise(r=>c.toBlob(r,'image/png'))],'x.png',{type:'image/png'}))}$('file').files=d.files;await $('file').onchange()})()"""); A.wait_for_timeout(500); A.click("#ppgo")
    warte(B, "document.querySelectorAll('#msgs .msg.pic').length===%d" % (b0 + 3)); B.wait_for_timeout(800)
    r1 = B.evaluate("(()=>{const e=[...document.querySelectorAll('#msgs .msg.fg')].slice(-3).map(x=>x.getBoundingClientRect());return e.length===3&&e[0].width>e[1].width*1.9&&Math.abs(e[1].top-e[2].top)<1&&e[2].left>e[1].right&&e[1].top>e[0].bottom})()")
    r2 = B.evaluate("(()=>{const e=[...document.querySelectorAll('#msgs .msg.fg')].at(-1);delete e.rec.x;const s=document.createElement('span');s.className='rx';e.append(s);fotoRaster();const w=!e.classList.contains('fg');s.remove();fotoRaster();return w&&e.classList.contains('fg')})()")
    pruef("N29.4", "Foto-Raster: Drei Fotos liegen als Raster, bleiben aber einzelne Nachrichten; ein Foto mit Reaktion steht für sich", r1 and r2, f"{r1} {r2}")
    schr = A.evaluate("(async()=>{await document.fonts.ready;return [...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family).sort().join()})()")
    pruef("N29.5", "Die Schriften stecken in der Datei: trotz strenger CSP geladen, ohne Verbindung zu einem Schrift-Server", "Text12" in schr and "Titel12" in schr and not re.search(r"url\((?!data:|\"data:|#)", open(os.path.join(APP, "index.html"), encoding="utf-8").read().split("<body")[0]), schr)
    A.evaluate("home()"); A.click("#navset"); a1 = A.is_visible("#guard"); A.evaluate("page('konto')"); A.wait_for_timeout(400); a2 = not A.is_visible("#navset"); A.click("[data-page=konto] .up"); A.wait_for_timeout(400); a3 = A.is_visible("#mehero") and A.is_visible("#navset"); A.click("[data-go=chats]"); A.wait_for_timeout(400)
    pruef("N29.6", "Untere Leiste: führt zu Einstellungen, Chats, Kontakten und Profil und ist auf Unterseiten weg", a1 and a2 and a3 and A.is_visible("#chatplus"), f"{a1} {a2} {a3}")

    # ---------- N30 Version 1.3: PIN, Suche, Nachrichten-Menü ----------
    _, V = browser(b, "V"); V.goto(URL); V.click("#start"); V.fill("#newname", "Vera")
    ohne_pw = not V.is_visible("#pin1") and not V.is_visible("#create .main"); V.click("#sugo"); mit_pw = V.is_visible("#pin1") and not V.is_visible("#newname")
    V.click("#suback"); zurueck = V.is_visible("#newname") and V.input_value("#newname") == "Vera"; V.click("#sugo"); V.fill("#pin1", PW); V.fill("#pin2", PW); V.click("#create .main")
    V.wait_for_selector("#home:not([hidden])", timeout=90000); idv = V.evaluate("me.id"); warte(V, "$('myid')&&me.id&&$('welcome').innerText.replace(/\\s/g,'').includes(me.id)")
    begruesst = V.inner_text("#wtitle") == "Hallo Vera" and idv in re.sub(r"\s", "", V.inner_text("#welcome")) and V.is_visible("#wqr14"); V.click("#wgo"); V.click("#s14in .gr151 >> nth=0"); V.click("#s14go"); V.click("#rgx16")
    _, W = browser(b, "W"); idw = anlegen(W)
    V.evaluate("tab('settings');page('security')"); V.evaluate("(()=>{const x=document.querySelector('[data-sel=quickMode]')||[...document.querySelectorAll('[data-page=security] select')].find(s=>[...s.options].some(o=>o.value==='pin'));x.value='pin';x.dispatchEvent(new Event('change',{bubbles:true}))})()"); V.wait_for_timeout(500)
    V.fill("#qpw", PW); V.fill("#q1", "482913"); V.fill("#qw2", "482913"); V.click("#qform .main"); V.wait_for_timeout(5000)
    V.evaluate("lock()"); V.wait_for_timeout(1500); pin_da = not V.is_visible("#home")
    for z in "482913":
        V.evaluate("z=>{const k=[...document.querySelectorAll('#lock button')].find(x=>x.innerText.trim()===z&&x.offsetParent);if(k)k.click()}", z); V.wait_for_timeout(120)
    V.evaluate("(()=>{const k=[...document.querySelectorAll('#pinkeys button')].pop();if(k&&k.offsetParent)k.click()})()")
    pin_auf = warte(V, "!$('home').hidden&&!!me", 40)
    pruef("N30.1", "PIN einrichten geht (war in 1.2 kaputt) und öffnet die App danach", pin_da and pin_auf, f"{pin_da} {pin_auf} {V.inner_text('#error')[:120]}")
    if not pin_auf: V.reload(); V.wait_for_timeout(1500)
    V.evaluate("tab('settings');page('main')"); V.wait_for_timeout(500); V.fill("#qs", "lesebest"); V.wait_for_timeout(500); treffer = "Lesebestätigungen" in V.inner_text("#sethits"); V.fill("#qs", "xyzxyz"); V.wait_for_timeout(300); nichts = V.is_visible("#setnix"); V.fill("#qs", "")
    pruef("N30.2", "Suche in den Einstellungen findet Zeilen auf Unterseiten, ohne etwas zu senden", treffer and nichts, f"{treffer} {nichts}")

    # ---------- N32 Version 1.4: Aussehen überall ----------
    pruef("N32.1", "ID anlegen in zwei Schritten: Name, dann Passwort. Zurück behält den Namen, am Ende steht die eigene ID mit QR-Code da", ohne_pw and mit_pw and zurueck and begruesst, f"{ohne_pw} {mit_pw} {zurueck} {begruesst}")
    W.evaluate("addContact(%r)" % idv); W.evaluate("chat(%r)" % idv); warte(W, "open&&open.keys&&!!open.keys[%r]" % idv); W.wait_for_timeout(900)
    erst = W.is_visible("#erst14") and W.is_visible("#erstja") and W.is_visible("#erstnein") and "genau eine Nachricht" in W.inner_text("#erst14") and "verbunden" not in W.inner_text("#chat")
    sag(W, "Hallo Vera"); warte(V, "!!(me.pending||{})[%r]" % idw); V.evaluate("chat(%r)" % idw); V.wait_for_timeout(800); V.click("#reqok"); V.wait_for_timeout(800)
    W.evaluate("chat(%r)" % idv); W.wait_for_timeout(600); vorher = W.evaluate("both(open,%r)" % idv); W.evaluate("chatMsgs(%r).then(async l=>{for(const r of l)open.bubbles.get(r.key)&&open.bubbles.get(r.key).remove()})" % idv)
    gegenseitig_pruefen(W, V, idw, idv); fertig = warte(W, "both(open,%r)" % idv, 60)
    pruef("N32.2", "Neuer Kontakt: Beide Wege zum Verifizieren stehen da, und bis dahin geht nur eine Nachricht. „Verbunden“ gibt es erst nach dem gegenseitigen Verifizieren", erst and not vorher and fertig, f"{erst} {vorher} {fertig}")
    # Aufnahme: nur ihre eigenen Knöpfe (in 1.2 standen Plus, Mikrofon und zwei Senden-Knöpfe gleichzeitig da)
    W.evaluate("recUi(true)"); W.wait_for_timeout(400); aufn = [W.is_visible(x) for x in ("#recx", "#recgo", "#recw", "#rect")]; rest = [W.is_visible(x) for x in ("#attach", "#mic", "#text", "#send>.main")]; W.evaluate("recUi(false)"); W.wait_for_timeout(300); danach = W.is_visible("#attach") and W.is_visible("#mic") and W.is_visible("#text")
    pruef("N32.3", "Beim Aufnehmen sind nur Löschen, Zeit, Tonwelle und Senden zu sehen, danach wieder die normale Schreibleiste", all(aufn) and not any(rest) and danach, f"{aufn} {rest} {danach}")
    # Kopfzeile bei langem Namen, kleinem Handy und großer Schrift
    W.set_viewport_size({"width": 360, "height": 700}); W.evaluate("(()=>{me.nick={...(me.nick||{}),[%r]:'Annika-Marie Schneider-Oberhausen von der Alm'};me.font='130';save();look()})()" % idv); W.evaluate("home()"); W.evaluate("chat(%r)" % idv); W.wait_for_timeout(1000)
    kopf = W.evaluate("(()=>{const r=$('csearch').getBoundingClientRect(),p=$('peer').getBoundingClientRect(),t=$('safetytitle').getBoundingClientRect();return [r.right<=innerWidth&&r.width>30,t.right<=r.left+1,p.right<=t.right,$('peer').classList.contains('vf'),document.documentElement.scrollWidth<=innerWidth]})()")
    pruef("N32.4", "Langer Name, kleines Gerät, große Schrift: Lupe und grüner Haken bleiben sichtbar", all(kopf), str(kopf))
    W.set_viewport_size({"width": 390, "height": 844}); W.evaluate("(()=>{delete me.nick[%r];me.font='';save();look()})()" % idv)
    # Gruppe über die neuen Seiten: ungeprüfte Kontakte gehen nicht
    W.evaluate("addContact(%r)" % ida); W.wait_for_timeout(600); W.evaluate("home();tab('contacts')"); W.click("#addbtn"); W.wait_for_timeout(500); W.click("#asgroup"); W.wait_for_timeout(700)
    W.click(f"#s14in .z14[data-id='{ida}']", force=True); W.wait_for_timeout(300); gesperrt = W.evaluate("$('s14go').disabled"); W.click(f"#s14in .z14[data-id='{idv}']"); W.wait_for_timeout(300); W.click("#s14go"); W.wait_for_timeout(500)
    W.fill("#s14in input:not([type=file])", "Wandern"); W.click("#s14go"); gr = warte(W, "Object.values(me.groups||{}).some(g=>g.name==='Wandern')", 40); gid = W.evaluate("(Object.entries(me.groups||{}).find(([,g])=>g.name==='Wandern')||[])[0]")
    ms = W.evaluate("me.groups[%r].members" % gid) if gid else []
    pruef("N32.5", "Neue Gruppe in zwei Schritten: Nur verifizierte oder bestätigte Kontakte kommen hinein", gesperrt and gr and set(ms) == {idw, idv}, f"{gesperrt} {gr} {len(ms)}")
    da = warte(V, "Object.values(me.groups||{}).some(g=>g.name==='Wandern')", 40)
    W.evaluate("chat(%r)" % gid); W.wait_for_timeout(1200); W.evaluate("info(true)"); W.wait_for_timeout(800); zeilen = W.evaluate("[...$('gview').children].map(x=>x.innerText)")
    W.click("#gview .z14:last-child"); W.wait_for_timeout(500); W.click("#fen14 .z14:has-text('Zum Admin machen')"); adm = warte(W, "isAdm(me.groups[%r],%r)" % (gid, idv), 30)
    ganz = warte(V, "isAdm(me.groups[%r],%r)" % (gid, idv), 40); W.wait_for_timeout(600)
    W.click("#gview .z14:last-child"); W.wait_for_timeout(500); W.click("#fen14 .z14.rot, #fen14 .rot .z14"); W.wait_for_timeout(500); fragt = W.is_visible("#confirm"); W.click("#cfno"); W.wait_for_timeout(400); bleibt = W.evaluate("me.groups[%r].members.length" % gid) == 2
    pruef("N32.6", "Gruppenseite: Admin machen kommt beim anderen an, Entfernen fragt vorher nach", da and adm and ganz and fragt and bleibt and len(zeilen) == 3, f"{da} {adm} {ganz} {fragt} {bleibt} {zeilen}")
    # Weiterleiten zeigt den Gruppennamen, Wechsel von Chat zu Chat zeigt sofort die Nachrichten
    W.evaluate("chat(%r)" % idv); W.wait_for_timeout(900); sag(W, "Weiter damit"); W.evaluate("msgTap({target:[...document.querySelectorAll('#msgs .msg')].pop()})"); W.wait_for_timeout(500); W.click("#fwdbtn"); W.wait_for_timeout(400); lst = W.inner_text("#cplist"); W.click("#cpno"); W.wait_for_timeout(300)
    W.evaluate("chat(%r)" % gid); W.wait_for_timeout(700); W.evaluate("chat(%r)" % idv); W.wait_for_timeout(700); voll = W.evaluate("document.querySelectorAll('#msgs .msg').length") > 0
    pruef("N32.7", "Weiterleiten zeigt den Namen der Gruppe statt der Kennung, und der Wechsel zwischen zwei Chats zeigt sofort die Nachrichten", "Wandern" in lst and str(gid) not in lst and voll, f"{lst[:80]!r} {voll}")
    W.evaluate("home();tab('settings');page('secstat')"); W.wait_for_timeout(500); fehlt = W.inner_text("#st_fehlt"); tun = W.inner_text("#st_tun"); zu = not W.evaluate("$('ssmore').open")
    pruef("N32.8", "Sicherheitsstatus sagt ehrlich, dass eine unabhängige Prüfung fehlt, und nennt unverifizierte Kontakte", "Fachfirma" in fehlt and ida in tun and idv not in tun and zu, f"{fehlt[:80]!r} {tun[:80]!r}")
    W.evaluate("home();tab('contacts')"); W.click("#addbtn"); W.wait_for_timeout(500); W.click("#asgroup"); W.wait_for_timeout(500); e1 = W.is_visible("#seite14"); W.keyboard.press("Escape"); W.wait_for_timeout(500); e2 = not W.is_visible("#seite14")
    pruef("N32.9", "Escape und Zurück schließen immer nur das oberste Fenster", e1 and e2 and W.is_visible("#home"), f"{e1} {e2}")
    V.context.close(); W.context.close()

    # ---------- N33 Version 1.4.1: kaputte Nachrichten von einem bestätigten Kontakt mit veränderter App ----------
    _, M = browser(b, "M"); idm = anlegen(M); _, K = browser(b, "K"); idk = anlegen(K)
    M.evaluate("addContact(%r)" % idk); K.evaluate("addContact(%r)" % idm); gegenseitig_pruefen(M, K, idm, idk)
    warte(M, "mineOk(%r)" % idk, 60); warte(K, "mineOk(%r)" % idm, 60)
    def roh33(t): return M.evaluate("([z,t])=>pair(z).then(p=>send(p,t,true)).then(()=>'ok',e=>'!'+e.message)", [idk, t])
    J = json.dumps
    for t in ["\0group:" + J({"g": "A" * 16, "n": "Test", "m": [idm, idk, ["ABCDEFGH"]]}) + "\nx", "\0group:" + J({"g": "C" * 16, "n": "Echt", "m": [idm, idk], "a": [None, {}, [idk]]}) + "\nhallo",
              "\0react:" + J({"e": "☑", "id": ["A" * 16], "w": ["ABCDEFGH"], "v": [0]}), "\0vok:" + J({"t": ["A" * 22], "p": ["A" * 43]}), "\0react:" + J({"id": "__proto__", "e": "👍"}), "Probe33"]: roh33(t)
    da = warte(K, "chatMsgs(%r).then(l=>l.some(x=>x.text==='Probe33'))" % idm, 60)
    liste = K.evaluate("(()=>{try{home();list();return 'ok'}catch(e){return String(e)}})()"); gr = K.evaluate("Object.values(me.groups||{}).map(g=>g.name)")
    pruef("N33.1", "Eine kaputte Gruppen-Einladung von einem bestätigten Kontakt wird verworfen, die Chatliste und echte Gruppen gehen weiter", da and liste == "ok" and gr == ["Echt"], f"{da} {liste} {gr}")
    # So sah der Speicher eines Betroffenen mit Version 1.4 aus
    K.evaluate("([a,b])=>{me.groups={...me.groups,['Z'.repeat(16)]:{name:'Kaputt',members:[a,b,['ABCDEFGH']]}};save();flushSave()}", [idm, idk])
    K.reload(); K.wait_for_timeout(1200); K.fill("#pin", PW); K.evaluate("$('unlock').requestSubmit()"); auf = warte(K, "!$('home').hidden&&!!priv", 40)
    heil = auf and K.evaluate("(()=>{try{list();return Object.values(me.groups).every(g=>g.members.every(x=>typeof x==='string'))}catch(e){return false}})()")
    pruef("N33.2", "Wer mit Version 1.4 schon ausgesperrt war, kommt mit 1.4.1 wieder in seine App", heil, f"{auf} {heil}")
    M.context.close(); K.context.close()

    # ---------- N34 Version 1.5: Dateien, Alles aus dem Chat, Rückgängig, Tarnung, Notfall-Feld, Umzug ----------
    _, M = browser(b, "M"); idm = anlegen(M); _, K = browser(b, "K"); idk = anlegen(K)
    M.evaluate("addContact(%r)" % idk); K.evaluate("addContact(%r)" % idm); gegenseitig_pruefen(M, K, idm, idk)
    for x, y in ((M, idk), (K, idm)): warte(x, "mineOk(%r)&&(me.vby||{})[%r]" % (y, y), 60)
    M.evaluate("chat(%r)" % idk); K.evaluate("chat(%r)" % idm); M.wait_for_timeout(1200); vor = len(NETZ)
    inhalt = os.urandom(900000); M.set_input_files("#dfile", {"name": "Geheimplan-Zebra.pdf", "mimeType": "application/pdf", "buffer": inhalt}); M.wait_for_timeout(300); M.click("#fen14 .kn14")
    an = warte(K, "document.querySelectorAll('#msgs .dat15').length===1", 60); da = K.evaluate("chatMsgs(open.id).then(async l=>{const r=l.find(isDat);return [datInfo(r).n,await bigGet('v',r.mid)]})") if an else ["", ""]
    pruef("N34.1", "Eine Datei kommt vollständig und unverändert mit ihrem Namen an", da[0] == "Geheimplan-Zebra.pdf" and base64.b64decode(da[1]) == inhalt, da[0])
    offen = [n for n in NETZ[vor:] if "Zebra" in str(n) or ".pdf" in str(n) or base64.b64encode(inhalt).decode()[3000:3060] in str(n)]
    pruef("N34.2", "Der Server sieht weder Namen noch Art noch Inhalt der Datei, nur Umschläge in den festen Größen", not offen, str(offen)[:200])
    namen = K.evaluate("['../../a.txt','x\\u202egnp.exe','a\\u0000b.pdf','...','C:\\\\x\\\\y.doc','n'.repeat(300)+'.pdf'].map(datName)")
    boes = K.evaluate("[{n:['a'],s:1,x:'A'.repeat(43)+'='},{n:'a',s:-1,x:'A'.repeat(43)+'='},{n:'a',s:1,x:'kurz'},null].map(datMeta)")
    pruef("N34.3", "Dateinamen werden gesäubert (keine Ordner, keine unsichtbaren oder umdrehenden Zeichen), kaputte Angaben verworfen", namen[:5] == ["a.txt", "xgnp.exe", "ab.pdf", "Datei", "y.doc"] and len(namen[5]) <= 80 and namen[5].endswith(".pdf") and boes == [None] * 4, f"{namen} {boes}")
    M.evaluate("([z,t])=>pair(z).then(p=>send(p,t,true))", [idk, "\0xyz:geheim"]); M.evaluate("([z,t])=>pair(z).then(p=>send(p,t,true))", [idk, "danach"]); warte(K, "chatMsgs(%r).then(l=>l.some(x=>x.text==='danach'))" % idm, 40); warte(K, "$('msgs').innerText.includes('danach')", 10)
    pruef("N34.4", "Unbekannte Steuerzeilen zeigt die App nie roh an", not any("xyz" in x for x in blasen(K)) and any("aktualisiere" in x for x in blasen(K)))
    K.evaluate("info(true)"); K.wait_for_timeout(700); zeile = K.inner_text("#mediaz15"); K.evaluate("$('mediaz15').firstChild.click()"); K.wait_for_timeout(500); seite = K.inner_text("#s14in"); zu = K.evaluate("zurueck14()&&$('seite14').hidden"); K.evaluate("info(false)")
    pruef("N34.5", "Alles aus dem Chat zeigt die Datei nach Monat, Zurück schließt nur diese Seite", "1 Datei" in zeile and "Geheimplan-Zebra.pdf" in seite and zu, f"{zeile!r} {seite[:80]!r}")
    zahl = "Promise.all([tx('msgs','readonly',o=>o.count()),tx('out','readonly',o=>o.count())])"
    v0 = K.evaluate(zahl); K.evaluate("home()"); K.wait_for_timeout(500); K.evaluate("document.querySelector('#chats .swipe .del').click()"); K.wait_for_timeout(900); v1 = K.evaluate(zahl); K.click("#undo15 button"); K.wait_for_timeout(900); v2 = K.evaluate(zahl)
    K.evaluate("document.querySelector('#chats .swipe .del').click()"); K.wait_for_timeout(6000); ende = K.evaluate("undo15===null&&$('undo15').hidden")
    pruef("N34.6", "Gelöscht wird sofort wirklich, Rückgängig holt alles samt Datei zurück, nach 5 Sekunden ist auch der Zwischenspeicher leer", v1 == [0, 0] and v2 == v0 and ende, f"{v0} {v1} {v2} {ende}")
    roh = json.loads(K.evaluate("localStorage.getItem(STORE)"))
    pruef("N34.7", "Dem Gerätespeicher sieht man nicht an, ob es einen Notfall-Code gibt: Das Feld ist immer gefüllt", len(roh["panic"]["h"]) == 44 and roh["panic"]["v"] == 2 and "panicOn" not in roh and not K.evaluate("me.panicOn"))
    K.evaluate("home();tab('settings');page('konto')"); K.fill("#movepw", PW) if K.is_visible("#movepw") else K.evaluate("p=>{$('movepw').value=p}", PW); K.evaluate("$('moveform').requestSubmit()"); warte(K, "!$('moveready').hidden", 30)
    um = K.evaluate("moveBlob.slice(0,7).text().then(t=>[t,moveName,$('movecode').textContent.replace(/-/g,'').length])")
    pruef("N34.8", "Übertragungs-Datei: 16-stelliger Code mit Argon2id wie bei der Sicherung, keine ID im Dateinamen", um == ["OMMOVE2", "OneMessageSecret-Umzug.onemessage", 16], str(um))
    M.evaluate("me.q={mode:'calc',v:2,dev:true,salt:'AAAA',saltV:'AAAA',iv:'AAAA',locked:'AAAA',tag:1};save();flushSave()"); M.evaluate("lock()"); M.wait_for_timeout(2000); sicht = M.evaluate("document.body.innerText")
    pruef("N34.9", "Wer früher den getarnten Rechner benutzt hat, sieht das normale Passwort-Feld und kommt mit dem Passwort hinein", M.is_visible("#pin") and not M.locator("#ckeys").count() and "echner" not in sicht and (M.fill("#pin", PW) or M.evaluate("$('unlock').requestSubmit()") or warte(M, "!$('home').hidden", 60)), sicht[:200])
    M.context.close(); K.context.close()

    # ---------- N35 Version 1.5.1: Melden überall, Regeln vor dem Anlegen lesbar ----------
    _, S = browser(b, "S"); S.goto(URL); S.wait_for_timeout(1200); n0 = sum(1 for x in NETZ if x[0] == "S" and x[1].startswith(SERVER)); start = S.inner_text("#intro")
    S.click("[data-recht='2']"); S.wait_for_timeout(300); regeln = S.inner_text("#seite14"); S.click("#s14go"); zu = S.evaluate("$('seite14').hidden"); S.click("[data-recht='1']"); S.wait_for_timeout(300); ds = S.inner_text("#seite14"); S.click("#s14back")
    pruef("N35.5", "Nutzungsregeln und Datenschutz lassen sich vor dem Anlegen einer ID lesen, ohne Anfrage an den Server; nirgends steht mehr „Testversion“",
          "mindestens 18" in start and "Schutz von Kindern" in regeln and zu and "Speicherdauer" in ds and S.evaluate("$('seite14').hidden") and sum(1 for x in NETZ if x[0] == "S" and x[1].startswith(SERVER)) == n0 and "Testversion" not in S.content(), f"{zu} {regeln[:60]!r}")
    S.context.close()
    _, P1 = browser(b, "P1"); i1 = anlegen(P1); _, P2 = browser(b, "P2"); i2 = anlegen(P2); _, P3 = browser(b, "P3"); i3 = anlegen(P3)
    for X, ix, Y, iy in ((P1, i1, P2, i2), (P1, i1, P3, i3), (P2, i2, P3, i3)):
        X.evaluate("home()"); Y.evaluate("home()"); X.evaluate("addContact(%r)" % iy); Y.evaluate("addContact(%r)" % ix); gegenseitig_pruefen(X, Y, ix, iy)
        for V, v in ((X, iy), (Y, ix)): warte(V, "mineOk(%r)&&(me.vby||{})[%r]" % (v, v), 60)
    P1.evaluate("home()"); g35 = P1.evaluate("(async()=>{const g=randomId();me.groups={...me.groups,[g]:{name:'Ausflug',members:[me.id,%r,%r]}};save();await chat(g);await post(open,'Gruppe „Ausflug“ erstellt');return g})()" % (i2, i3))
    for V in (P2, P3): warte(V, "!!(me.groups||{})[%r]" % g35); V.evaluate("home()"); V.evaluate("chat(%r)" % g35)
    P3.wait_for_timeout(1200); sag(P3, "BOESE-Nachricht"); sag(P3, "ANDERE-Nachricht"); warte(P2, "[...document.querySelectorAll('#msgs .msg')].some(m=>m.innerText.includes('ANDERE'))")
    P2.wait_for_timeout(600); LETZTE = "select reporter is not null, target_code, target_id, reason, coalesce(details,''), coalesce(evidence,'') from public.abuse_reports order by id desc limit 1"; ANZ = "select count(*) from public.abuse_reports"
    a0 = db(ANZ)[0][0]; P2.evaluate("msgTap({target:[...document.querySelectorAll('#msgs .msg')].find(m=>m.innerText.includes('BOESE'))})"); P2.wait_for_timeout(500); P2.click("#mrep151"); P2.wait_for_timeout(400); sperre = P2.evaluate("$('s14go').disabled")
    P2.click("[data-grund=harass]"); P2.fill(".me151 textarea", "Bitte ansehen"); P2.evaluate("[...document.querySelectorAll('.me151 label input')].at(-1).checked=false"); P2.click("#s14go"); warte(P2, "$('seite14').hidden", 20); r1 = db(LETZTE)[0]
    pruef("N35.1", "Eine Nachricht melden: Ohne Grund geht es nicht, mit geht genau diese Nachricht und keine andere",
          sperre and db(ANZ)[0][0] == a0 + 1 and r1[0] and r1[1] == P2.evaluate("serverId(%r)" % i3) and r1[2:4] == (i3, "harass") and "Ausflug" in r1[4] and "Bitte ansehen" in r1[4] and "BOESE" in r1[5] and "ANDERE" not in r1[5] and not P2.evaluate("!!(me.blocked||{})[%r]" % i3), str(r1))
    P2.evaluate("info(true)"); P2.wait_for_timeout(700); P2.click("#grep151"); P2.wait_for_timeout(400); P2.click("[data-grund=spam]"); P2.click("#s14go"); warte(P2, "$('seite14').hidden", 20); r2 = db(LETZTE)[0]
    P2.click("#grep151"); P2.wait_for_timeout(400); P2.click("[data-grund=child]"); P2.evaluate("document.querySelector('.me151 label input').checked=true"); P2.click("#s14go"); warte(P2, "$('seite14').hidden", 20); r3 = db(LETZTE)[0]
    P1.wait_for_timeout(500); P1.evaluate("info(true)"); P1.wait_for_timeout(600); boss = P1.is_visible("#grep151"); P1.evaluate("info(false)"); eigen = P3.evaluate("(()=>{msgTap({target:[...document.querySelectorAll('#msgs .msg.me')].at(-1)});const h=$('mrep151').hidden;closeSheet();return h})()")
    pruef("N35.2", "Eine Gruppe melden: Nachrichten gehen nur mit, wenn man es einschaltet. Eigene Gruppen und eigene Nachrichten lassen sich nicht melden",
          r2[1] == P2.evaluate("serverId(%r)" % i1) and r2[2:4] == (g35, "spam") and r2[5] == "" and r3[3] == "child" and "BOESE" in r3[5] and "ANDERE" in r3[5] and not boss and eigen, f"{r2} {r3} {boss} {eigen}")
    P2.locator("#gview .z14").last.click(); P2.wait_for_timeout(400); P2.locator("#fen14 .z14.rot", has_text="Melden").click(); P2.wait_for_timeout(400); P2.click("[data-grund=scam]"); P2.click("#s14go"); warte(P2, "$('seite14').hidden", 20); r4 = db(LETZTE)[0]
    pruef("N35.3", "Eine Person in der Gruppe melden und dabei blockieren", r4[2:4] == (i3, "scam") and r4[5] == "" and P2.evaluate("!!(me.blocked||{})[%r]" % i3), str(r4))
    P2.evaluate("info(false)"); P2.evaluate("chat(%r)" % i1); P2.wait_for_timeout(700); EINGRIFF["P2"] = lambda r, inhalt, antwort: r.abort() or True if inhalt.get("f") == "report_user" else False
    P2.evaluate("melden151({id:%r})" % i1); P2.wait_for_timeout(300); P2.click("[data-grund=other]"); P2.fill(".me151 textarea", "bleibt stehen"); P2.click("#s14go"); fe = warte(P2, "$('error').textContent.length>0", 40); a1 = db(ANZ)[0][0]
    steht = P2.evaluate("[$('seite14').hidden,$('s14go').disabled,document.querySelector('.me151 textarea').value,!!(me.blocked||{})[%r]]" % i1); EINGRIFF.pop("P2")
    P2.click("#s14go"); warte(P2, "$('seite14').hidden", 30)
    pruef("N35.4", "Kein Netz beim Melden: Die Meldung bleibt mit dem Text stehen, nichts wird blockiert, der zweite Versuch kommt an", fe and steht == [False, False, "bleibt stehen", False] and db(ANZ)[0][0] == a1 + 1 and P2.evaluate("!!(me.blocked||{})[%r]" % i1), f"{fe} {steht}")
    for V in (P1, P2, P3): V.context.close()

    # ---------- N36 Version 1.6, Teil 1: Rundgang, Darstellung, Verdecken, Falsche Passwörter ----------
    _, R = browser(b, "R"); R.goto(URL); R.click("#start"); R.fill("#newname", "Rita"); R.click("#sugo"); R.fill("#pin1", PW); R.fill("#pin2", PW); R.click("#create .main"); R.wait_for_selector("#home:not([hidden])", timeout=90000); idr = R.evaluate("me.id")
    R.click("#wgo"); R.wait_for_timeout(300); R.locator("#s14in .z14", has_text="Standard").click(); R.click("#s14go"); R.wait_for_timeout(300); ti = []; pas = []
    for k in range(5):
        ti.append(R.inner_text("#s14in h1")); pas.append(R.evaluate("$('s14in').scrollHeight-$('s14in').clientHeight<=1")); s1 = R.inner_text("#s14in") if k == 0 else s1
        if k < 4: R.click("#s14go"); R.wait_for_timeout(120)
    zur = R.click("#s14back") or R.inner_text("#s14in h1"); R.click("#s14go"); R.locator("#s14in .z14", has_text="ID sichern").click(); R.wait_for_timeout(500)
    ziel = R.is_visible("[data-page=sichern]") and R.evaluate("$('seite14').hidden&&!$('rgx16')")
    R.evaluate("home();tab('settings');page('discover')"); R.wait_for_timeout(300); R.click("#rg16g .z14"); R.wait_for_timeout(200); wieder = R.inner_text("#s14in h1") == ti[0]; R.click("#rgx16"); weg = R.evaluate("$('seite14').hidden")
    pruef("N36.1", "Rundgang nach dem Anlegen: fünf Seiten ohne Abgeschnittenes, Zurück, Überspringen, Zeilen führen ans Ziel, unter Entdecken wieder da",
          len(set(ti)) == 5 and all(pas) and zur == ti[3] and ziel and wieder and weg and s1.count("Nachricht nur verschlüsselt") == 2 and "Uhrzeit" in s1, f"{ti} {pas} {zur} {ziel} {wieder} {weg}")
    R.evaluate("home();tab('settings');page('look')"); R.wait_for_timeout(400); werte = []
    for k, v in (("theme", "light"), ("accent", "blue"), ("face", "rund"), ("font", "115"), ("wall", "dots"), ("bubble", "square")):
        R.locator("[data-page=look] .row", has=R.locator("[data-sel=%s]" % k)).click(); R.wait_for_timeout(200); R.click("#fen14 [data-v='%s']" % v); an = R.get_attribute("#fen14 [data-v='%s']" % v, "aria-pressed"); R.evaluate("fensterZu14()")
        werte.append(R.evaluate("[setting(%r),document.querySelector('[data-page=look] [data-sel=%s]').closest('.row').innerText.replace(/\\s+/g,' ').trim()]" % (k, k)) + [an])
    pruef("N36.2", "Darstellung: alle sechs Einstellungen lassen sich im Fenster wählen, die Zeile zeigt den neuen Wert, keine Kacheln mehr",
          [w[0] for w in werte] == ["light", "blue", "rund", "115", "dots", "square"] and all(w[2] == "true" for w in werte) and "Blau" in werte[1][1] and "Rund" in werte[2][1] and R.locator("[data-page=look] .seg13").count() == 0, str(werte))
    KON = """()=>{const L=c=>{const f=c.map(x=>{x/=255;return x<=.03928?x/12.92:((x+.055)/1.055)**2.4});return .2126*f[0]+.7152*f[1]+.0722*f[2]},r=[],Z=s=>(s.match(/rgba?\\([^)]+\\)/g)||[]).map(x=>x.match(/[\\d.]+/g).map(Number));
      for(const t of ['light','dark','oled'])for(const a of ['green','blue','violet','orange']){me.theme=t;me.accent=a;look();const d=document.createElement('div');d.className='msg me';$('msgs').append(d);const c=getComputedStyle(d),bg=c.backgroundImage==='none'?Z(c.backgroundColor):Z(c.backgroundImage),f=Z(c.color)[0];
        for(const b of bg){const x=L(f.slice(0,3)),y=L(b.slice(0,3));r.push([t,a,+((Math.max(x,y)+.05)/(Math.min(x,y)+.05)).toFixed(2)])}d.remove()}return r}"""
    kon = R.evaluate(KON); pruef("N36.3", "Eigene Nachrichten sind in jedem Design und jeder Farbe gut lesbar (Kontrast mindestens 4,5)", len(kon) >= 12 and min(k[2] for k in kon) >= 4.5, str(sorted(kon, key=lambda k: k[2])[:4]))
    R.evaluate("home()"); _, Q = browser(b, "Q"); idq = anlegen(Q); R.evaluate("addContact(%r)" % idq); Q.evaluate("addContact(%r)" % idr); gegenseitig_pruefen(R, Q, idr, idq)
    warte(R, "mineOk(%r)&&(me.vby||{})[%r]" % (idq, idq), 60); warte(Q, "mineOk(%r)&&(me.vby||{})[%r]" % (idr, idr), 60)
    R.evaluate("home();chat(%r)" % idq); R.wait_for_timeout(600); Q.evaluate("home();chat(%r)" % idr); Q.wait_for_timeout(600); sag(Q, "Heimlich https://example.org/x"); warte(R, "document.querySelectorAll('#msgs .msg').length>0")
    UN = "(()=>{const m=[...document.querySelectorAll('#msgs .msg')].at(-1);return [...m.children].filter(x=>x.tagName!=='SMALL').map(x=>getComputedStyle(x).filter)})()"
    vor = R.evaluate(UN); R.evaluate("(()=>{const x=document.querySelector('[data-set=hideMsgs]');x.checked=true;x.onchange()})()"); R.wait_for_timeout(300); zu = R.evaluate(UN); bx = R.locator("#msgs .msg").last.bounding_box(); px, py = bx["x"] + 40, bx["y"] + bx["height"] / 2
    R.mouse.move(px, py); R.mouse.down(); R.wait_for_timeout(700); auf = R.evaluate(UN); menue = R.evaluate("!$('sheet').hidden"); R.mouse.up(); R.wait_for_timeout(400); danach = R.evaluate(UN); menue2 = R.evaluate("!$('sheet').hidden")
    R.locator("#msgs .msg a").first.click(); R.wait_for_timeout(500); kurz = R.evaluate("!$('sheet').hidden&&$('confirm').hidden"); R.evaluate("closeSheet()")
    pruef("N36.4", "Nachrichten verdecken: aus ab Werk, dann unscharf, nur beim Gedrückthalten lesbar, kurzes Tippen öffnet das Menü statt des Links",
          all("blur" not in x for x in vor) and vor and all("blur" in x for x in zu) and all("blur" not in x for x in auf) and not menue and not menue2 and all("blur" in x for x in danach) and kurz, f"{vor} {zu} {auf} {menue} {menue2} {danach} {kurz}")
    # Falsche Passwörter
    R.evaluate("home();tab('settings');page('notfall')"); R.wait_for_timeout(300); aus = R.inner_text("#fp16s"); R.click("#fp16"); R.wait_for_timeout(300); R.click("#s14go"); R.wait_for_timeout(700); R.locator("#s14in .z14", has_text="10 Fehlversuchen").click(); R.wait_for_timeout(300); R.evaluate("seiteWeg14()"); an = R.inner_text("#fp16s")
    def falsch(p, n):
        for _ in range(n):
            p.evaluate("me.waitLeft=0;save()"); p.fill("#pin", "falsch-%s" % secrets.token_hex(3)); p.evaluate("$('unlock').requestSubmit()"); warte(p, "$('pin').value===''||!localStorage.getItem(STORE)", 40); p.wait_for_timeout(150)
    R.evaluate("lock()"); R.wait_for_timeout(1500); falsch(R, 7); t7 = R.inner_text("#falsch15"); R.reload(); R.wait_for_timeout(1000); n7 = R.evaluate("me.fpn")
    # Speicherfehler beim Prüfen zählt nicht
    R.evaluate("window.__p=pwKey;pwKey=async()=>{throw new Error('Speicher')};me.waitLeft=0"); R.fill("#pin", "irgendwas"); R.evaluate("$('unlock').requestSubmit()"); R.wait_for_timeout(600); nk = R.evaluate("me.fpn"); R.evaluate("pwKey=window.__p;me.waitLeft=0;save()")
    R.fill("#pin", PW); R.evaluate("$('unlock').requestSubmit()"); R.wait_for_selector("#home:not([hidden])", timeout=60000); n0_ = R.evaluate("me.fpn"); R.evaluate("lock()"); R.wait_for_timeout(1500)
    falsch(R, 9); t9 = R.inner_text("#falsch15"); da9 = R.evaluate("!!localStorage.getItem(STORE)"); R.context.set_offline(True); R.evaluate("me.waitLeft=0;save()"); R.fill("#pin", "falsch-letzt"); R.evaluate("window.__w=panicWipe;panicWipe=async()=>{localStorage.setItem('leer16','1');await window.__w()};$('unlock').requestSubmit()")
    R.wait_for_timeout(6000); R.context.set_offline(False); R.goto(URL); R.wait_for_timeout(1500); rest = R.evaluate(GERAET_DUMP); weg10 = R.evaluate("!localStorage.getItem(STORE)&&!!localStorage.getItem('leer16')")
    pruef("N36.5", "Falsche Passwörter: aus ab Werk, warnt ab drei übrigen Versuchen, zählt nach Neustart weiter, Fehler des Geräts zählen nicht, das richtige Passwort setzt zurück",
          aus == "Aus" and "10" in an and "Noch 3 Versuche" in t7 and n7 == 7 and nk == 7 and n0_ == 0 and "Noch ein Versuch" in t9 and da9, f"{aus} {an} {t7} {n7} {nk} {n0_} {t9} {da9}")
    pruef("N36.6", "Beim zehnten falschen Passwort ist das Gerät leer, auch ohne Internet: keine ID, keine Nachrichten im Speicher", weg10 and idr not in rest and not kommt_vor(rest, "Heimlich"), f"{weg10}")
    falsch(Q, 0); Q.evaluate("lock()"); Q.wait_for_timeout(1500); falsch(Q, 12); ohne = Q.evaluate("[!!localStorage.getItem(STORE),$('falsch15').innerText]")
    pruef("N36.7", "Ist es ausgeschaltet, löscht auch das zwölfte falsche Passwort nichts, und es steht keine Warnung da", ohne[0] and "leert" not in ohne[1], str(ohne)); R.context.close(); Q.context.close()
    def pwf(X, w): X.wait_for_selector("#pwf17"); X.fill("#pwf17", w); X.evaluate("document.querySelector('#fen14 .pw17').requestSubmit()"); X.wait_for_timeout(1500)
    # ---------- N37 Version 1.6, Teil 2: Notfall-Kontakte ----------
    def paar(X, Y, ix, iy):
        X.evaluate("home();addContact(%r)" % iy); Y.evaluate("home();addContact(%r)" % ix); gegenseitig_pruefen(X, Y, ix, iy)
        return warte(X, "gut16(%r)" % iy, 60) and warte(Y, "gut16(%r)" % ix, 60)
    def codeaus(X): return X.locator("#s14in .nkc16 b").all_inner_texts()
    _, O = browser(b, "O"); io = anlegen(O); _, H = browser(b, "H"); ih = anlegen(H); _, J = browser(b, "J"); ij = anlegen(J)
    g1 = paar(O, H, io, ih); g2 = paar(O, J, io, ij); O.evaluate("home()"); H.evaluate("home()"); J.evaluate("home()")
    O.evaluate("tab('settings');page('notfall')"); aus = [O.inner_text("#nk16s"), O.inner_text("#hr16s"), O.evaluate("[...document.querySelectorAll('[data-set=newDevWarn]')].some(x=>x.checked)")]
    for i, P in ((ih, H), (ij, J)):
        O.evaluate("nkSeite()"); O.locator("#s14in .z14", has_text="Kontakt hinzufügen").click(); O.locator("#fen14 .z14", has_text=i).click(); O.wait_for_timeout(300)
        warte(P, "!!(me.nkAsk||{})[%r]" % io, 40); P.evaluate("chat(%r)" % io); P.wait_for_selector("#fen14 .nka16"); P.click("#fen14 .nka16"); warte(O, "me.nk.find(k=>k.id===%r).st==='yes'" % i, 40)
    worte = {}
    for i in (ih, ij):
        O.evaluate("nkSeite()"); O.locator("#s14in .z14", has_text=i).click(); O.wait_for_selector("#s14in .nkc16", timeout=30000); worte[i] = codeaus(O)
    O.evaluate("nkSeite()"); ber = O.inner_text("#s14in"); O.locator("#s14in .z14", has_text="Zwei Kontakte gemeinsam").click(); pwf(O, PW); O.wait_for_timeout(1500); zwei = O.evaluate("[me.nkNeed,me.nkp.n,me.nkp.l.length]"); O.evaluate("seiteWeg14()")
    pruef("N37.1", "Notfall-Kontakte: aus ab Werk, nur mit beim Treffen verifizierten Kontakten, der Kontakt muss zustimmen, jeder bekommt einen eigenen Code aus drei Wörtern",
          g1 and g2 and aus == ["Aus", "Aus", False] and len(re.findall(r"\bBereit\b", ber)) == 2 and all(len(w) == 3 for w in worte.values()) and worte[ih] != worte[ij] and zwei == [2, 2, 2], f"{g1} {g2} {aus} {worte} {zwei}")
    O.evaluate("flushSave()"); ger = O.evaluate(GERAET_DUMP); srvd = json.dumps([[str(c) for c in z] for z in db("select * from public.helper_slots")]); netz = [x[2] for x in NETZ if x[0] in "OHJ"]
    slot = O.evaluate("me.nkp.l.map(x=>x[0])"); beide = [w for l in worte.values() for w in l]
    pruef("N37.2", "Der Code steht nirgends: nicht im offenen Speicher, nicht beim Server, nicht im Netz. Der Server weiß nicht, wer der Notfall-Kontakt ist",
          not any(w in srvd or any('"%s"' % w in n for n in netz) for w in beide) and not any(" ".join(l) in ger for l in worte.values()) and ih not in srvd and O.evaluate("serverId(%r)" % ih) not in srvd and all(s in srvd for s in slot), srvd[:300])
    liste = H.evaluate("W16.de.split(' ')"); H.evaluate("home();chat(%r)" % io); H.wait_for_timeout(700); sag(H, "wir sehen uns"); falschw = [w for w in liste if w not in worte[ih]][:3]
    n0 = H.evaluate("chatMsgs(%r).then(l=>l.length)" % io); H.fill("#text", " ".join(falschw)); H.evaluate("$('send').requestSubmit()"); H.wait_for_selector("#fen14 .nkr16"); H.click("#fen14 .nkr16"); warte(H, "$('fen14').hidden", 30); H.wait_for_timeout(300)
    fa = H.inner_text("#error"); da1 = db("select count(*) from public.users where id=%s", O.evaluate("mySid"))[0][0]
    H.fill("#text", " ".join(worte[ih]).upper()); H.evaluate("$('send').requestSubmit()"); H.wait_for_selector("#fen14 .nkr16"); H.click("#fen14 .nkr16"); warte(H, "$('fen14').innerText.includes('Der Code stimmt')", 30); wart = H.inner_text("#fen14"); H.evaluate("fensterZu14()")
    n1 = H.evaluate("chatMsgs(%r).then(l=>l.length)" % io); osid = O.evaluate("mySid"); da2 = db("select count(*) from public.users where id=%s", osid)[0][0]; lebt = O.evaluate("nkWach()") is False and O.evaluate("!!localStorage.getItem(STORE)")
    pruef("N37.3", "Drei Wörter gehen nie als Nachricht raus. Ein falscher Code löscht nichts und wird gezählt. Bei zwei nötigen Kontakten reicht einer nicht",
          n0 == n1 and "Übrige Versuche: 4" in fa and da1 == 1 and "zweite" in wart and da2 == 1 and lebt, f"{n0} {n1} {fa[-200:]} {da1} {wart[:80]} {da2} {lebt}")
    # Ein böser Server behauptet, es sei gelöscht worden: Die App prüft das selbst nach
    luege = O.evaluate("(async()=>{const a=api;let r;api=async n=>n==='nk_check'?['ab'.repeat(32),'cd'.repeat(32)]:null;r=await nkWach();api=a;return [r,!!localStorage.getItem(STORE)]})()")
    pruef("N37.4", "Der Server allein kann kein Gerät leeren: Behauptet er nur, ein Kontakt habe gelöscht, bleibt alles da", luege == [False, True], str(luege))
    O.evaluate("lock()"); O.wait_for_timeout(1200); O.goto("about:blank")
    J.evaluate("home();chat(%r)" % io); J.wait_for_timeout(700); J.evaluate("info(true)"); J.wait_for_timeout(300); J.click("#nkin16"); J.fill("#nkw16", ", ".join(worte[ij])); J.click("#fen14 .nka16"); J.wait_for_selector("#fen14 .nkr16"); J.click("#fen14 .nkr16"); warte(J, "$('fen14').innerText.includes('ist gelöscht')", 30); jw = J.inner_text("#fen14"); J.evaluate("fensterZu14()")
    weg = db("select (select count(*) from public.users where id=%s)+(select count(*) from public.inbox where box=%s)", osid, osid)[0][0]; jl = J.evaluate("(async()=>[!!me.contacts[%r],(await chatMsgs(%r)).length])()" % (io, io))
    O.goto(URL); leer = warte(O, "!me||!me.id", 30); O.wait_for_timeout(1500); rest = O.evaluate(GERAET_DUMP)
    pruef("N37.5", "Mit dem zweiten Code ist die ID auf dem Server weg, das gesperrte Gerät leert sich beim Start ohne Passwort, der Chat verschwindet auch beim Notfall-Kontakt",
          "ist gelöscht" in jw and weg == 0 and leer and io not in rest and jl == [False, 0], f"{jw[:60]} {weg} {leer} {jl} {io in rest}")
    # ---------- N38 Stiller Hilferuf ----------
    _, U = browser(b, "U"); iu = anlegen(U); g3 = paar(U, J, iu, ij); U.evaluate("home();flushSave()"); J.evaluate("home()"); ohne = U.evaluate("JSON.stringify(JSON.parse(localStorage.getItem(STORE)).hrx).length")
    U.evaluate("hrSeite()"); U.locator("#s14in .z14", has_text="Kontakt hinzufügen").click(); U.locator("#fen14 .z14", has_text=ij).click(); U.fill("#hrc16", PW); U.fill("#hrt16", "HILFE-Text bitte kommen"); U.click("#s14go"); U.wait_for_timeout(4000); gleichpw = U.evaluate("!me.hr")
    U.fill("#hrc16", "sonnig77"); U.click("#s14go"); warte(U, "!!me.hr&&$('seite14').hidden", 40); berj = warte(U, "me.hr&&me.hr.l[%r].ok===1" % ij, 40); U.evaluate("flushSave()"); mit = U.evaluate("JSON.stringify(JSON.parse(localStorage.getItem(STORE)).hrx).length"); offen = U.evaluate("localStorage.getItem(STORE)")
    pruef("N38.1", "Hilferuf: Der Code darf nicht das Passwort sein, der Kontakt wird vorher bereit gemacht, und dem Speicher sieht man nicht an, ob er eingerichtet ist",
          g3 and gleichpw and berj and ohne == mit and ij not in offen and "HILFE" not in offen and "sonnig" not in offen, f"{g3} {gleichpw} {berj} {ohne} {mit}")
    U.evaluate("lock()"); U.wait_for_timeout(1500); U.fill("#pin", "sonnig77"); U.evaluate("$('unlock').requestSubmit()"); warte(U, "$('pin').value===''", 30); U.wait_for_timeout(300); bild = U.inner_text("body"); zahl = U.evaluate("[me.fails||0,me.fpn||0,!VK]")
    an = warte(J, "$('fen14').innerText.includes('braucht Hilfe')", 40); jt = J.inner_text("#fen14"); J.evaluate("fensterZu14()"); jn = J.evaluate("chatMsgs(%r).then(l=>l.map(r=>r.text))" % iu)
    pruef("N38.2", "Der Hilfe-Code auf dem Sperrbildschirm: Es steht nur „Falsches Passwort“ da, die App bleibt zu, nichts wird gezählt, und beim Kontakt kommt der Hilferuf an",
          "Falsches Passwort" in bild and "Hilfe" not in bild and zahl == [0, 0, True] and an and "HILFE-Text" in jt and sum("HILFE-Text" in t for t in jn) == 1, f"{zahl} {an} {jt[:80]} {jn} {bild[-120:]}")
    klar = any("HILFE" in x[2] or "HILFE" in x[1] for x in NETZ if x[0] == "U"); U.evaluate("me.waitLeft=60000;save()"); U.fill("#pin", "sonnig77"); U.evaluate("$('unlock').requestSubmit()"); warte(J, "chatMsgs(%r).then(l=>l.filter(r=>r.text.includes('HILFE')).length===2)" % iu, 40)
    zweit = J.evaluate("chatMsgs(%r).then(l=>l.filter(r=>r.text.includes('HILFE')).length)" % iu); J.evaluate("fensterZu14()"); U.evaluate("me.waitLeft=0;save()")
    U.context.set_offline(True); U.fill("#pin", "sonnig77"); U.evaluate("$('unlock').requestSubmit()"); U.wait_for_timeout(5000); U.context.set_offline(False); warte(J, "chatMsgs(%r).then(l=>l.filter(r=>r.text.includes('HILFE')).length===3)" % iu, 40); dritt = J.evaluate("chatMsgs(%r).then(l=>l.filter(r=>r.text.includes('HILFE')).length)" % iu); J.evaluate("fensterZu14()")
    pruef("N38.3", "Der Hilferuf geht auch während der Wartezeit und kommt nach einem Funkloch noch an. Im Netz ist der Text nie lesbar", not klar and zweit == 2 and dritt == 3, f"{klar} {zweit} {dritt}")
    # PIN-Sperre und normales Entsperren danach
    U.fill("#pin", PW); U.evaluate("$('unlock').requestSubmit()"); U.wait_for_selector("#home:not([hidden])", timeout=60000); U.evaluate("hrSeite()"); U.locator("#s14in .z14", has_text="Testnachricht senden").click(); probe = warte(J, "$('fen14').innerText.includes('Test von')", 40); J.evaluate("fensterZu14()")
    U.evaluate("hrSeite()"); U.locator("#s14in .z14", has_text="Hilferuf ausschalten").click(); pwf(U, PW); warte(U, "!me.hr", 20); U.evaluate("flushSave()"); aus2 = [U.evaluate("JSON.stringify(JSON.parse(localStorage.getItem(STORE)).hrx).length") == mit, U.evaluate("hrHit('sonnig77')") is None, warte(J, "!(me.hrFrom||{})[%r]" % iu, 40)]
    pruef("N38.4", "Die Probe ist beim Kontakt als Test zu erkennen. Ausgeschaltet gilt der Code nicht mehr, und der Kontakt vergisst den Schlüssel", probe and all(aus2), f"{probe} {aus2}")
    # Auf der PIN-Sperre, und danach löschen lassen, während die App offen ist
    U.evaluate("home();tab('settings');page('security')"); U.evaluate("(()=>{const x=document.querySelector('[data-sel=quickMode]')||[...document.querySelectorAll('[data-page=security] select')].find(s=>[...s.options].some(o=>o.value==='pin'));x.value='pin';x.dispatchEvent(new Event('change',{bubbles:true}))})()"); U.wait_for_timeout(500)
    U.fill("#qpw", PW); U.fill("#q1", "482913"); U.fill("#qw2", "482913"); U.click("#qform .main"); warte(U, "!!me.q", 30); U.evaluate("home();hrSeite()"); hinw = "nur Zahlen" in U.inner_text("#s14in"); U.locator("#s14in .z14", has_text="Kontakt hinzufügen").click(); U.locator("#fen14 .z14", has_text=ij).click(); U.fill("#hrc16", "771144"); U.click("#s14go"); warte(U, "!!me.hr&&$('seite14').hidden", 40); warte(U, "me.hr&&me.hr.l[%r].ok===1" % ij, 40)
    U.evaluate("lock()"); U.wait_for_timeout(1500)
    for z in "771144": U.evaluate("z=>{const k=[...document.querySelectorAll('#lock button')].find(x=>x.innerText.trim()===z&&x.offsetParent);if(k)k.click()}", z); U.wait_for_timeout(100)
    U.evaluate("(()=>{const k=[...document.querySelectorAll('#pinkeys button')].pop();if(k&&k.offsetParent)k.click()})()"); pinan = warte(J, "$('fen14').innerText.includes('braucht Hilfe')", 40); J.evaluate("fensterZu14()"); U.wait_for_timeout(1500); pz = U.evaluate("[me.fails||0,!VK,$('lock').innerText.includes('Falsche PIN')||$('error').innerText.includes('Falsche PIN')]")
    pruef("N38.5", "Der Hilfe-Code geht auch auf der PIN-Sperre: Es steht nur „Falsche PIN“ da, nichts wird gezählt", hinw and pinan and pz == [0, True, True], f"{hinw} {pinan} {pz}")
    U.reload(); U.wait_for_timeout(1500); U.evaluate("me.q=null;save();lock()"); U.wait_for_timeout(800); U.reload(); U.wait_for_timeout(1200); U.fill("#pin", PW); U.evaluate("$('unlock').requestSubmit()"); U.wait_for_selector("#home:not([hidden])", timeout=60000)
    # ---------- N39 Anderer Schlüssel bei einem Kontakt ----------
    usid = U.evaluate("mySid"); echt = db("select ik, sk from public.olm_ids where user_id=%s", usid)[0]; hs = H.evaluate("mySid")
    J.evaluate("home()"); db("update public.olm_ids set ik=m.ik, sk=m.sk from public.olm_ids m where m.user_id=%s and olm_ids.user_id=%s", hs, usid)
    J.evaluate("delete sess[%r];chat(%r)" % (iu, iu)); J.wait_for_timeout(900); vorher = db("select count(*) from public.inbox where box=%s", usid)[0][0]
    J.evaluate("post(open,'DARF-NICHT-RAUS').catch(()=>{})"); warte(J, "!!document.querySelector('.ks16')", 20); karte = J.locator(".ks16").count() and J.inner_text(".ks16"); zu = J.evaluate("[canWrite(open,%r),$('peersub').textContent,$('text').offsetParent===null||$('text').disabled]" % iu); raus = any("DARF-NICHT" in x[2] for x in NETZ)
    J.click(".ks16 button"); J.wait_for_timeout(300); ft = J.inner_text("#fen14"); J.locator("#fen14 .nkz16").click(); J.wait_for_timeout(1200); bleibt = J.evaluate("kal16(%r)" % iu); J.evaluate("home()"); J.wait_for_timeout(400); lt = J.inner_text("#home")
    db("update public.olm_ids set ik=%s, sk=%s where user_id=%s", echt[0], echt[1], usid); J.evaluate("chat(%r)" % iu); J.wait_for_timeout(700); J.click(".ks16 button"); J.locator("#fen14 .nkz16").click(); wieder = warte(J, "!kal16(%r)&&!document.querySelector('.ks16')&&canWrite(open,%r)" % (iu, iu), 20)
    pruef("N39.1", "Anderer Schlüssel bei einem Kontakt: Karte im Chat, Hinweis in Kopfzeile und Liste, Schreiben gesperrt, nichts geht raus. Mit dem richtigen Schlüssel geht es weiter",
          karte and "Anderer Schlüssel bei" in karte and zu[0] is False and "Anderer Schlüssel" in zu[1] and not raus and "ungewöhnlich" in ft and bleibt and "Anderer Schlüssel" in lt and wieder, f"{karte} {zu} {raus} {bleibt} {wieder} {lt[:200]}")
    # ---------- N40 Warnung bei neuem Gerät ----------
    U.evaluate("home();me.newDevWarn=false;save()"); U.wait_for_timeout(500); kalt = U.evaluate("(async()=>{const c=reauth;reauth=async()=>{throw new Error('Anmeldung fehlgeschlagen')};await ngPruef();const a=$('fen14').hidden;me.newDevWarn=true;const n=reauth;reauth=async()=>{throw new Error('Kein Internet')};await ngPruef();const b=$('fen14').hidden;reauth=n;await ngPruef();const t=$('fen14').innerText;reauth=c;return [a,b,t]})()")
    U.locator("#fen14 .nkr16").click(); U.wait_for_timeout(300); hi = U.inner_text("#s14in"); U.evaluate("seiteWeg14()")
    pruef("N40.1", "Warnung bei neuem Gerät: aus ab Werk, kein Alarm bei fehlendem Internet, sonst ein Fenster mit klaren Schritten", kalt[0] and kalt[1] and "neuen Gerät" in kalt[2] and "Bescheid" in hi and "neue ID" in hi, f"{kalt} {hi[:200]}")
    J.evaluate("home();chat(%r)" % iu); J.wait_for_timeout(700); sag(J, "Alles wieder gut"); warte(U, "chatMsgs(%r).then(l=>l.some(r=>r.text==='Alles wieder gut'))" % ij, 40); J.evaluate("home()"); U.evaluate("me.newDevWarn=false;save();home();nkSeite()"); U.locator("#s14in .z14", has_text="Kontakt hinzufügen").click(); U.locator("#fen14 .z14", has_text=ij).click(); warte(J, "!!(me.nkAsk||{})[%r]" % iu, 40); J.evaluate("chat(%r)" % iu); J.wait_for_selector("#fen14 .nka16"); J.click("#fen14 .nka16"); warte(U, "me.nk[0].st==='yes'", 40)
    U.evaluate("nkSeite()"); U.locator("#s14in .z14", has_text=ij).click(); U.wait_for_selector("#s14in .nkc16", timeout=30000); w = codeaus(U); U.evaluate("seiteWeg14()"); J.fill("#text", " ".join(w)); J.evaluate("$('send').requestSubmit()"); J.wait_for_selector("#fen14 .nkr16"); J.click("#fen14 .nkr16"); warte(J, "$('fen14').innerText.includes('ist gelöscht')", 30)
    pruef("N40.2", "Ist die App auf dem verlorenen Gerät gerade offen, leert sie sich von selbst", warte(U, "!me||!me.id", 120))
    for V in (O, H, J, U): V.context.close()

    # ---------- N42 Version 1.7: Schutz abschalten nur mit Passwort, Uhr, einfache Passwörter ----------
    def paar(X, Y, ix, iy):
        X.evaluate("home();addContact(%r)" % iy); Y.evaluate("home();addContact(%r)" % ix); gegenseitig_pruefen(X, Y, ix, iy)
        return warte(X, "gut16(%r)" % iy, 60) and warte(Y, "gut16(%r)" % ix, 60)
    def helfer(X, Y, ix, iy):
        X.evaluate("nkSeite()"); X.locator("#s14in .z14", has_text="Kontakt hinzufügen").click(); X.locator("#fen14 .z14", has_text=iy).click(); warte(Y, "!!(me.nkAsk||{})[%r]" % ix, 40); Y.evaluate("chat(%r)" % ix); Y.wait_for_selector("#fen14 .nka16"); Y.click("#fen14 .nka16"); warte(X, "me.nk.find(k=>k.id===%r).st==='yes'" % iy, 40)
        X.evaluate("nkSeite()"); X.locator("#s14in .z14", has_text=iy).click(); X.wait_for_selector("#s14in .nkc16", timeout=30000); w = X.locator("#s14in .nkc16 b").all_inner_texts(); X.evaluate("seiteWeg14()"); Y.evaluate("home()"); return w
    _, O = browser(b, "O"); O.goto(URL); O.click("#start"); O.is_visible("#sugo") and O.click("#sugo"); arm = []
    for w in ("12345678", "passwort1", "qwertzuiop", "aaaaaaaa", "20011224", "hallo1234"):
        O.fill("#pin1", w); O.fill("#pin2", w); O.click("#create .main"); O.wait_for_timeout(250); arm.append("zu leicht" in O.inner_text("#error") and O.evaluate("!me"))
    gut = O.evaluate("['Regen Birne Kabel Mond','xK3-vorne-Tasse','Fahrrad-Wolke-77'].map(zuEinfach17)"); pins = O.evaluate("['123456','000000','121212','987654','482913','73019264'].map(pinEinfach17)"); O.context.close()
    pruef("N42.1", "Zu einfache Passwörter und PINs werden abgelehnt, gute gehen", all(arm) and gut == [False] * 3 and pins == [True] * 4 + [False] * 2, f"{arm} {gut} {pins}")
    _, O = browser(b, "O"); io = anlegen(O); _, H = browser(b, "H"); ih = anlegen(H); _, J = browser(b, "J"); ij = anlegen(J); g = [paar(O, H, io, ih), paar(O, J, io, ij)]
    for P in (O, H, J): P.evaluate("home()")
    O.evaluate("tab('settings')"); O.wait_for_timeout(300); unten = O.evaluate("(()=>{const r=[...document.querySelectorAll('[data-page=main] .row')].filter(x=>x.offsetParent);return r.at(-1).id})()"); O.evaluate("page('security')"); O.wait_for_timeout(300); O.click("#nf17"); O.wait_for_timeout(600); np = O.inner_text("[data-page=notfall]")
    pruef("N42.2", "Eigene Seite Notfallschutz mit allen fünf Funktionen, „Alle Daten löschen“ steht ganz unten in den Einstellungen", unten == "panicnow" and all(x in np for x in ("Notfall-Kontakte", "Warnung bei neuem Gerät", "Notfall-Code", "Stiller Hilferuf", "Fehlversuche")), f"{unten} {np[:300]}")
    wh = helfer(O, H, io, ih); O.evaluate("nkSeite()"); O.locator("#s14in .z14", has_text=ih).click(); O.locator("#fen14 .z14", has_text="Entfernen").click(); pwf(O, "falsch-falsch"); r1 = O.evaluate("me.nk.length"); O.evaluate("fensterZu14()"); O.wait_for_timeout(300)
    n1 = O.evaluate("me.nk.length"); O.evaluate("me.blocked={[%r]:1};save();enter&&0" % ih); dbn = db("select count(*) from public.helper_slots")[0][0]; O.evaluate("me.blocked={};save()")
    O.evaluate("me.wipeAt=10;me.panicOn=true;save();fpSeite()"); O.locator("#s14in .z14", has_text="Nie").click(); O.wait_for_selector("#pwf17"); O.evaluate("fensterZu14()"); O.wait_for_timeout(200); w0 = O.evaluate("me.wipeAt"); O.evaluate("fpSeite()"); O.locator("#s14in .z14", has_text="Nie").click(); pwf(O, PW); w1 = O.evaluate("me.wipeAt"); O.evaluate("seiteWeg14()")
    O.evaluate("page('notfall')"); O.wait_for_timeout(500); O.evaluate("me.newDevWarn=true;save();look();document.querySelector('[data-set=newDevWarn]').checked=true"); O.evaluate("(()=>{const x=document.querySelector('[data-set=newDevWarn]');x.checked=false;x.onchange()})()"); O.wait_for_selector("#pwf17"); O.evaluate("fensterZu14()"); nd = O.evaluate("me.newDevWarn&&document.querySelector('[data-set=newDevWarn]').checked")
    O.evaluate("(()=>{const x=document.querySelector('[data-sel=lockAfter]');x.value='900';x.onchange()})()"); O.wait_for_selector("#pwf17"); O.evaluate("fensterZu14()"); la = O.evaluate("String(setting('lockAfter'))")
    pruef("N42.3", "Notfall-Kontakt entfernen, Fehlversuche, Warnung und längere Sperrzeit brauchen das Passwort. Falsch oder abgebrochen ändert nichts", all(g) and r1 == 1 and n1 == 1 and dbn == 1 and w0 == 10 and w1 == 0 and nd and la == "0", f"{g} {r1} {n1} {dbn} {w0} {w1} {nd} {la}")
    O.evaluate("void pwFrage('T','x','ok')"); O.wait_for_selector("#pwf17")
    for k in range(5):
        if O.evaluate("!$('lock').hidden"): break
        O.fill("#pwf17", "falsch%d-xx" % k); O.evaluate("document.querySelector('#fen14 .pw17').requestSubmit()"); O.wait_for_timeout(1300)
    zu = warte(O, "!$('lock').hidden&&!priv", 20); O.wait_for_timeout(800)
    # Uhr vorstellen hebt die Wartezeit nicht auf, auch nicht nach Neuladen
    O.evaluate("me.fails=7;me.waitLeft=200000;save()"); O.evaluate("window.__d=Date.now;Date.now=()=>__d()+86400000"); O.fill("#pin", PW); O.evaluate("$('unlock').requestSubmit()"); O.wait_for_timeout(600); t1 = O.inner_text("#error"); O.reload(); O.wait_for_timeout(1500); rest = O.evaluate("wrongWait()"); O.wait_for_timeout(3000); rest2 = O.evaluate("wrongWait()"); O.evaluate("me.waitLeft=0;save()")
    pruef("N42.4", "Fünf falsche Passwörter in der Abfrage sperren die App. Die Uhr vorzustellen verkürzt die Wartezeit nicht, sie läuft nur bei offener App", zu and "geöffnet" in t1 and 150 < rest <= 200 and 1 <= rest - rest2 <= 8, f"{zu} {t1!r} {rest} {rest2}")
    roh = re.sub(r"base64,[A-Za-z0-9+/=]+", "", open(os.path.join(APP, "index.html"), encoding="utf-8").read()); namen = [x for x in ("Signal", "WhatsApp", "Whatsapp", "Telegram", "Threema", "TeleGuard") if re.search(r"\b%s\b" % x, roh)]; alt = [x for x in ("Handy", "Kundendienst", "Zeichensalat") if re.search(x, re.sub(r"(?m)^\s*//.*$|/\*.*?\*/", "", roh))]
    pruef("N42.5", "Keine Namen anderer Messenger in der App", not namen, f"{namen}"); print("alt", alt)
    # ---------- N43 Internetverbindung erforderlich ----------
    O.context.set_offline(True); O.fill("#pin", PW); O.evaluate("$('unlock').requestSubmit()"); warte(O, "$('error').textContent.includes('Internetverbindung')", 30); f1 = O.inner_text("#error"); st = O.evaluate("[!priv,!VK,me.fails,me.fpn||0]"); klar = O.evaluate("localStorage.getItem(STORE).includes('\"contacts\"')")
    O.fill("#pin", "ganz-falsch-1"); O.evaluate("$('unlock').requestSubmit()"); warte(O, "$('lock').innerText.includes('Falsches Passwort')", 20); f2 = O.inner_text("#lock"); fpn = O.evaluate("me.fpn"); O.context.set_offline(False); O.evaluate("me.waitLeft=0;save()"); O.fill("#pin", PW); O.evaluate("$('unlock').requestSubmit()"); auf = warte(O, "!!priv&&!$('home').hidden", 40)
    pruef("N43.1", "Mit Notfall-Kontakt öffnet sich die App ohne Internet nicht, auch mit richtigem Passwort. Fehlversuche zählen weiter, mit Internet geht es wieder", "Internetverbindung" in f1 and st[:2] == [True, True] and not klar and "Falsches Passwort" in f2 and fpn == 1 and auf, f"{f1!r} {st} {klar} {f2!r} {fpn} {auf}")
    O.evaluate("me.lockAfter='-1';save()"); O.context.set_offline(True); O.wait_for_timeout(1500); O.evaluate("{const p=performance.now.bind(performance);performance.now=()=>p()+301000}"); offz = warte(O, "typeof me==='undefined'||!priv", 40); O.context.set_offline(False); O.wait_for_timeout(1500)
    J.context.set_offline(True); J.evaluate("lock()"); J.wait_for_timeout(1200); J.context.set_offline(False)
    pruef("N43.2", "Ist die offene App fünf Minuten ohne Verbindung, sperrt sie sich", offz, f"{offz}")
    O.goto(URL); O.wait_for_timeout(1200); O.fill("#pin", PW); O.evaluate("$('unlock').requestSubmit()"); warte(O, "!!priv&&!$('home').hidden", 40)
    # ---------- N44 Sperren bei Inaktivität ----------
    O.evaluate("me.idleLock='60';save();{const p=performance.now.bind(performance);performance.now=()=>p()+52000}"); warn = warte(O, "$('fen14').innerText.includes('10 Sekunden')", 10); O.wait_for_timeout(300); O.click("#fen14 .nka16"); O.wait_for_timeout(1500); offen = O.evaluate("!!priv&&$('fen14').hidden"); O.wait_for_timeout(9500); offen = offen and O.evaluate("!!priv"); O.evaluate("{const p=performance.now.bind(performance);performance.now=()=>p()+46000}"); idl = warte(O, "!priv", 15); O.wait_for_timeout(1200)
    J.reload(); J.wait_for_timeout(800); J.fill("#pin", PW); J.evaluate("$('unlock').requestSubmit()"); warte(J, "!!priv&&!$('home').hidden", 40)
    O.fill("#pin", PW); O.evaluate("$('unlock').requestSubmit()"); warte(O, "!!priv&&!$('home').hidden", 40); O.evaluate("me.idleLock='0';save()")
    pruef("N44.1", "Sperren bei Inaktivität: Hinweis 10 Sekunden vorher, Antippen hält die App offen, sonst sperrt sie sich", warn and offen and idl, f"{warn} {offen} {idl}")
    # ---------- N45 Chats bei allen Kontakten löschen ----------
    O.evaluate("chat(%r)" % ij); O.wait_for_timeout(700); sag(O, "Hallo J, ganz normal"); warte(J, "chatMsgs(%r).then(l=>l.length>0)" % io, 40); aus = J.evaluate("!(me.nkWatch||{})[%r]" % io); O.evaluate("home();nkSeite()"); O.locator("#s14in label.z14", has_text="allen Kontakten").locator("input").click(); an = warte(J, "!!(me.nkWatch||{})[%r]" % io, 40) and warte(O, "(me.nkAllTo[%r]||{}).ok===1" % ij, 40)
    ld = J.evaluate("(async()=>{const a=api;api=async n=>n==='nk_check'?['ab'.repeat(32)]:a(n);await nkSchau();api=a;return !!me.contacts[%r]&&(await chatMsgs(%r)).length})()" % (io, io))
    H.evaluate("chat(%r)" % io); H.wait_for_timeout(700); H.fill("#text", " ".join(wh)); H.evaluate("$('send').requestSubmit()"); H.wait_for_selector("#fen14 .nkr16"); H.click("#fen14 .nkr16"); warte(H, "$('fen14').innerText.includes('ist gelöscht')", 30)
    J.evaluate("home();nkSchau()"); wegj = warte(J, "!me.contacts[%r]&&!(me.nkWatch||{})[%r]" % (io, io), 30) and J.evaluate("chatMsgs(%r).then(l=>l.length)" % io) == 0
    pruef("N45.1", "Chats bei allen Kontakten löschen: aus ab Werk, danach kennen die Kontakte nur Prüfwerte. Eine Lüge des Servers löscht nichts, eine echte Löschung entfernt den Chat überall", aus and an and ld and wegj, f"{aus} {an} {ld} {wegj}")
    for V in (O, H, J): V.context.close()
    # ---------- N46 Version 1.7, zweiter Teil: Kontakt löschen, Anfrage ablehnen, gelöschte ID ----------
    db("with x as (delete from public.rate_log returning 1) select count(*) from x")  # Bremse für neue IDs pro Stunde: hier kommen alle Geräte von einer Adresse
    def paar(X, Y, ix, iy):
        X.evaluate("home();addContact(%r)" % iy); Y.evaluate("home();addContact(%r)" % ix); gegenseitig_pruefen(X, Y, ix, iy)
        return warte(X, "gut16(%r)" % iy, 60) and warte(Y, "gut16(%r)" % ix, 60)
    def pwf(X, w): X.wait_for_selector("#pwf17"); X.fill("#pwf17", w); X.evaluate("document.querySelector('#fen14 .pw17').requestSubmit()"); X.wait_for_timeout(1500)
    def bild(P, n):
        d = os.environ.get("BILD17")
        if d: P.wait_for_timeout(700); P.screenshot(path=f"{d}/{n}.png")
    def dbn(P, k): return P.evaluate("chatMsgs(%r).then(l=>l.length)" % k)
    def kopf(P, k): P.evaluate("chat(%r).then(()=>info(true))" % k); P.wait_for_timeout(900)
    _, O = browser(b, "O"); io = anlegen(O); _, H = browser(b, "H"); ih = anlegen(H); _, J = browser(b, "J"); ij = anlegen(J); g = [paar(O, H, io, ih), paar(O, J, io, ij), paar(H, J, ih, ij)]
    for P in (O, H, J): P.evaluate("rgEnde16();home()")
    H.evaluate("me.profile={n:'Mara',p:'',v:randomId()};save();chat(%r)" % io); O.evaluate("chat(%r)" % ih); H.wait_for_timeout(1500); O.wait_for_timeout(800)
    sag(H, "Bist du morgen beim Training?"); sag(O, "Ja, um 18 Uhr"); ok = warte(O, "chatMsgs(%r).then(l=>l.length>=2)" % ih, 40) and warte(O, "who(%r)==='Mara'" % ih, 40)
    # Notfall-Kontakt sperrt das Löschen
    O.evaluate("me.nk=[{id:%r,s:'a'.repeat(64),r:'',st:'ask'}];save()" % ih); kopf(O, ih); O.locator("#kweg17").scroll_into_view_if_needed(); bild(O, "01-kontakt"); O.click("#kweg17"); O.wait_for_timeout(300); f1 = O.inner_text("#fen14"); bild(O, "02-notfall-sperre"); O.evaluate("fensterZu14();me.nk=[];save()")
    O.click("#kweg17"); O.wait_for_timeout(300); f2 = O.inner_text("#fen14"); bild(O, "03-loeschen"); O.click("#fen14 .nkr16"); warte(O, "!open&&!$('home').hidden", 20); O.wait_for_timeout(700)
    r = O.evaluate("(()=>{list();return [weg17(%r),konten17().length,!!(me.verified||{})[%r],!!(me.profiles||{})[%r],who(%r),$('contacts').innerText.includes('Mara')||$('chats').innerText.includes('Mara')]})()" % (ih, ih, ih, ih)); n = dbn(O, ih); roh = O.evaluate("tx('msgs','readonly',o=>o.getAll()).then(async l=>(await Promise.all(l.map(unseal))).filter(x=>x.chat===%r).length)" % ih)
    pruef("N46.1", "Kontakt löschen: Chat, Name und Verifizierung sind vom Gerät weg, der Kontakt steht in keiner Liste. Ein Notfall-Kontakt muss zuerst dort entfernt werden", all(g) and ok and "Entferne die Person zuerst dort" in f1 and "wird nicht benachrichtigt" in f2 and r == [True, 1, False, False, ih, False] and n == 0 and roh == 0, f"{g} {ok} {f1!r} {f2!r} {r} {n} {roh}")
    # Die Person merkt nichts und schreibt weiter: Es kommt als Anfrage an, mehrere Nachrichten, kein Foto
    H.evaluate("tab&&0"); still = H.evaluate("[$('peersub').textContent,!$('fen14').hidden,canWrite(open,open.id)]"); sag(H, "Hallo nochmal"); H.wait_for_timeout(1500); sag(H, "Hast du gelöscht?"); H.wait_for_timeout(1500)
    an = warte(O, "!!(me.pending||{})[%r]&&!weg17(%r)" % (ih, ih), 40) and warte(O, "chatMsgs(%r).then(l=>l.length===2)" % ih, 40); O.evaluate("chat(%r)" % ih); O.wait_for_timeout(1500); t = O.inner_text("#chat"); sicht = O.evaluate("[!$('reqbar').hidden,$('send').hidden,!!document.querySelector('.anf17')]"); bild(O, "04-anfrage")
    gel = H.evaluate("chatMsgs(%r).then(l=>{const x=l.at(-1);return [!!x.fail,!!Object.values(x.st)[0].dv,!!Object.values(x.st)[0].rd]})" % io)
    pruef("N46.2", "Schreibt die gelöschte Person weiter, erscheint das als neue Anfrage ohne Namen und Bild. Sie erfährt nichts, auch nicht durch Haken", "Verifiziert" in still[0] and still[1:] == [False, True] and an and "Neue Anfrage" in t and ih in t and "Mara" not in t and "Hallo nochmal" in t and sicht == [True] * 3 and gel == [False, False, False], f"{still} {an} {t!r} {sicht} {gel}")
    # Ablehnen: still weg, neue Nachricht ist wieder eine Anfrage; annehmen und neu verifizieren geht
    O.click("#reqno"); ab = warte(O, "!open&&weg17(%r)&&!(me.pending||{})[%r]" % (ih, ih), 20) and warte(O, "chatMsgs(%r).then(l=>l.length===0)" % ih, 10); sag(H, "Noch da?"); neu = warte(O, "!!(me.pending||{})[%r]" % ih, 40); O.evaluate("chat(%r)" % ih); O.wait_for_timeout(1000); O.click("#reqok"); O.wait_for_timeout(600); offen = O.evaluate("[$('reqbar').hidden,!document.querySelector('.anf17'),!(me.pending||{})[%r]]" % ih)
    H.evaluate("info(false)"); gegenseitig_pruefen(O, H, io, ih); beide = warte(O, "gut16(%r)" % ih, 60); O.evaluate("chat(%r)" % ih); H.evaluate("chat(%r)" % io); O.wait_for_timeout(1200); sag(O, "Jetzt wieder"); hin = warte(H, "chatMsgs(%r).then(l=>l.at(-1).text==='Jetzt wieder')" % io, 40); sag(H, "Super"); her = warte(O, "chatMsgs(%r).then(l=>l.at(-1).text==='Super')" % ih, 40); name = warte(O, "who(%r)==='Mara'" % ih, 40); pq = O.evaluate("pqState(%r)" % ih)
    pruef("N46.3", "Anfrage ablehnen entfernt sie still, die nächste Nachricht ist wieder eine Anfrage. Nach Annehmen und neuem Verifizieren läuft der Chat in beide Richtungen, Name und Quantenschutz sind wieder da", ab and neu and offen == [True] * 3 and beide and hin and her and name and pq == "yes", f"{ab} {neu} {offen} {beide} {hin} {her} {name} {pq}")
    # Löschen und blockieren
    kopf(O, ih); O.click("#kweg17"); O.locator("#fen14 button", has_text="Löschen und blockieren").click(); warte(O, "!open", 20); sag(H, "Kommt das an?"); O.wait_for_timeout(9000); bl = O.evaluate("[!!me.blocked[%r],weg17(%r),!(me.pending||{})[%r]]" % (ih, ih, ih)) + [dbn(O, ih)]
    O.evaluate("tab('settings');page('privacy')"); O.wait_for_timeout(500); liste = O.inner_text("#blockedlist"); O.evaluate("setBlock(%r,false);home();tab('chats')" % ih)
    pruef("N46.4", "Löschen und blockieren: Es kommt nichts mehr an, die ID steht unter Blockierte Kontakte", bl == [True, True, True, 0] and ih in liste, f"{bl} {liste!r}")
    # Gelöschte ID im Einzelchat und in der Gruppe
    J.evaluate("chat(%r)" % ih); H.evaluate("chat(%r)" % ij); J.wait_for_timeout(800); gid = J.evaluate("(async()=>{const g=randomId();me.groups={...me.groups,[g]:{name:'Training',members:[me.id,%r,%r]}};save();list();await chat(g);await post(open,'Gruppe „Training“ erstellt');return g})()" % (io, ih))
    warte(O, "!!(me.groups||{})[%r]" % gid, 40); warte(H, "!!(me.groups||{})[%r]" % gid, 40)
    O.evaluate("home()"); H.evaluate("home()"); gegenseitig_pruefen(O, H, io, ih); warte(O, "gut16(%r)" % ih, 60)
    J.evaluate("chat(%r)" % ih); H.evaluate("chat(%r)" % ij); J.wait_for_timeout(800); sag(J, "Hallo Mara"); warte(H, "chatMsgs(%r).then(l=>l.length>0)" % ij, 40)
    H.evaluate("(async()=>{await api('delete_account',auth());window.__del=1})()"); weg = warte(H, "window.__del===1", 20); H.context.close()
    sag(J, "Kommt das noch an?"); da = warte(J, "!$('fortbar').hidden", 30); J.wait_for_timeout(500); ft = J.inner_text("#fortbar"); er = J.inner_text("#error"); bild(J, "05-id-weg"); zu = J.evaluate("[$('send').hidden,fort17(%r)]" % ih)
    J.evaluate("home();chat(%r)" % ih); J.wait_for_timeout(2500); bleibt = J.evaluate("!$('fortbar').hidden&&fort17(%r)" % ih)
    pruef("N46.5", "Hat jemand seine ID gelöscht, sagt der Chat das mit einer Karte, ohne Server-Fehler. Schreiben geht nicht mehr, der Verlauf bleibt", weg and da and "Diese ID gibt es nicht mehr" in ft and "bis du ihn löschst" in ft and "Server-Fehler" not in er and zu == [True, True] and bleibt, f"{weg} {da} {ft!r} {er!r} {zu} {bleibt}")
    J.evaluate("chat(%r)" % gid); O.evaluate("chat(%r)" % gid); J.wait_for_timeout(1500); sag(J, "Training fällt aus"); ka = warte(O, "chatMsgs(%r).then(l=>l.some(x=>x.text==='Training fällt aus'))" % gid, 40); sag(O, "Alles klar"); kb = warte(J, "chatMsgs(%r).then(l=>l.some(x=>x.text==='Alles klar'))" % gid, 40); O.wait_for_timeout(1500)
    st = [P.evaluate("chatMsgs(%r).then(l=>l.filter(x=>x.mine&&(x.fail||stuck(x))).length)" % gid) for P in (J, O)]; hk = J.evaluate("[...document.querySelectorAll('#msgs .msg.me .tick')].at(-1).textContent"); J.evaluate("info(true)"); J.wait_for_timeout(600); mg = J.inner_text("#gview"); bild(J, "06-gruppe-id-weg")
    pruef("N46.6", "Gruppe mit einem gelöschten Mitglied: Nachrichten gehen an die anderen und gelten als gesendet, das Mitglied ist als gelöscht gekennzeichnet", ka and kb and st == [0, 0] and hk == "✓✓" and "ID gelöscht" in mg, f"{ka} {kb} {st} {hk} {mg!r}")
    # Gruppenname ändern: neuer Stand gewinnt, ältere Fassungen drehen ihn nicht zurück
    J.click("#gedit14"); J.fill("#gn17", "Training Dienstag"); J.fill("#fen14 textarea", "Treffpunkt und Zeiten"); bild(J, "07-gruppe-name"); J.locator("#fen14 .kn14", has_text="Speichern").click(); gn = warte(O, "me.groups[%r].name==='Training Dienstag'&&me.groups[%r].d==='Treffpunkt und Zeiten'" % (gid, gid), 40); O.wait_for_timeout(1500); kopf_ = O.inner_text("#peer"); sy = O.evaluate("[...document.querySelectorAll('#msgs .msg.sys')].map(x=>x.innerText).join('|')"); bild(O, "08-gruppe-neu")
    alt = O.evaluate("(()=>{const g=me.groups[%r],w=[(g.w||[0,0])[0],(g.w||[0,0])[1]+1];learnGroup({g:%r,n:'Training',m:g.members,u:true,w,d:g.d},%r);return me.groups[%r].name})()" % (gid, gid, ij, gid)); fremd = O.evaluate("(()=>{const g=me.groups[%r];learnGroup({g:%r,n:'Gekapert',nv:99,m:g.members,u:true,w:[9,9]},%r);return [me.groups[%r].name,(()=>{$('gedit14').hidden=false;info(true);return $('gedit14').hidden})()]})()" % (gid, gid, ih, gid))
    pruef("N47.1", "Gruppenname ändern: kommt bei allen an, auch in der Kopfzeile. Eine ältere Version stellt ihn nicht zurück, Mitglieder ohne Admin-Recht können ihn nicht ändern", gn and "Training Dienstag" in kopf_ and "Gruppenname geändert" in sy and alt == "Training Dienstag" and fremd == ["Training Dienstag", True], f"{gn} {kopf_!r} {sy!r} {alt} {fremd}")
    # Verlassen löscht den Verlauf wirklich, auch Reste früherer Versionen
    O.evaluate("putMsg({mid:'x:alt',u:'alt',chat:'AAAABBBBCCCCDDDD',peer:%r,mine:false,text:'Altlast',at:Date.now()})" % ij); O.evaluate("chat(%r).then(()=>info(true))" % gid); O.wait_for_timeout(800); vor = dbn(O, gid); O.evaluate("$('leave').onclick()&&0"); O.wait_for_selector("#confirm:not([hidden])"); vt = O.inner_text("#confirm"); O.click("#cfok"); raus = warte(O, "!open&&!me.groups[%r]" % gid, 40); warte(O, "chatMsgs(%r).then(l=>l.length===0)" % gid, 10); O.evaluate("home()"); O.wait_for_timeout(1500); nach = dbn(O, gid); rest = dbn(O, "AAAABBBBCCCCDDDD"); noch = O.evaluate("chatMsgs(%r).then(l=>l.length)" % ij); jm = warte(J, "!me.groups[%r].members.includes(%r)" % (gid, io), 40)
    pruef("N47.2", "Gruppe verlassen geht auch mit gelöschtem Mitglied und löscht den Verlauf aus der Datenbank, alte Reste ebenso. Andere Chats bleiben", vor > 0 and "Verlauf wird auf deinem Gerät gelöscht" in vt and raus and nach == 0 and rest == 0 and jm, f"{vor} {vt!r} {raus} {nach} {rest} {noch} {jm}")
    # Kontakt mit gelöschter ID entfernen: ganz weg, auch die Schlüssel
    J.evaluate("chat(%r)" % ih); J.wait_for_timeout(800); J.click("#fortgo"); J.wait_for_timeout(300); fw = J.inner_text("#fen14"); J.click("#fen14 .nkr16"); warte(J, "!open", 20); J.wait_for_timeout(500); lw = J.evaluate("[weg17(%r),konten17().includes(%r)]" % (ih, ih)); J.context.close(); O.context.close()
    pruef("N46.7", "Kontakt mit gelöschter ID lässt sich aus der Karte heraus löschen", "Löschen und blockieren" not in fw and lw == [True, False], f"{fw!r} {lw}")
    # ---------- N48 Mehrere Nachrichten auswählen ----------
    db("with x as (delete from public.rate_log returning 1) select count(*) from x")  # Bremse für neue IDs pro Stunde: hier kommen alle Geräte von einer Adresse
    def paar(X, Y, ix, iy):
        X.evaluate("home();addContact(%r)" % iy); Y.evaluate("home();addContact(%r)" % ix); gegenseitig_pruefen(X, Y, ix, iy)
        return warte(X, "gut16(%r)" % iy, 60) and warte(Y, "gut16(%r)" % ix, 60)
    def pwf(X, w): X.wait_for_selector("#pwf17"); X.fill("#pwf17", w); X.evaluate("document.querySelector('#fen14 .pw17').requestSubmit()"); X.wait_for_timeout(1500)
    def bild(P, n):
        d = os.environ.get("BILD17")
        if d: P.wait_for_timeout(700); P.screenshot(path=f"{d}/{n}.png")
    def dbn(P, k): return P.evaluate("chatMsgs(%r).then(l=>l.length)" % k)
    def kopf(P, k): P.evaluate("chat(%r).then(()=>info(true))" % k); P.wait_for_timeout(900)
    def tipp(P, i): P.locator("#msgs .wl17 button").nth(i).click(); P.wait_for_timeout(150)
    def pin(P, w, w2=None):
        if w2 is None: P.wait_for_selector("#clp17"); P.fill("#clp17", w)
        else: P.wait_for_selector("#cln17"); P.fill("#cln17", w); P.fill("#clw17", w2)
        P.evaluate("document.querySelector('#fen14 .pw17').requestSubmit()"); P.wait_for_timeout(1600)
    _, O = browser(b, "O"); io = anlegen(O); _, H = browser(b, "H"); ih = anlegen(H); _, J = browser(b, "J"); ij = anlegen(J); g = [paar(O, H, io, ih), paar(O, J, io, ij)]
    for P in (O, H, J): P.evaluate("rgEnde16();home()")
    O.evaluate("me.nick={[%r]:'Mara',[%r]:'Jonas'};save();chat(%r)" % (ih, ij, ih)); H.evaluate("chat(%r)" % io); O.wait_for_timeout(1200)
    for X, x in ((H, "Eins von Mara"), (O, "Zwei von mir"), (H, "Drei von Mara"), (O, "Vier von mir"), (O, "Fünf von mir")): sag(X, x); X.wait_for_timeout(1300)
    warte(O, "document.querySelectorAll('#msgs .msg').length===5", 30); O.wait_for_timeout(800)
    bx = O.evaluate("(()=>{const r=document.querySelectorAll('#msgs .msg')[2].getBoundingClientRect();return [r.left+40,r.top+r.height/2]})()"); O.mouse.move(*bx); O.mouse.down(); O.wait_for_timeout(900); O.mouse.up(); O.wait_for_timeout(700); bild(O, "10-menue"); O.click("#mehr17"); O.wait_for_timeout(300)
    s1 = O.inner_text("#wahl17n"); bl = O.evaluate("document.querySelectorAll('#msgs .msg')[1].getBoundingClientRect()"); O.mouse.click(bl["x"] + 10, bl["y"] + bl["height"] / 2); O.wait_for_timeout(300); s2 = O.inner_text("#wahl17n"); bild(O, "11-auswahl"); men = O.evaluate("$('sheet').hidden")
    O.click("#wahl17a"); s3 = O.inner_text("#wahl17n"); O.click("#wahl17a"); s4 = O.evaluate("[$('wahl17n').textContent,$('wahl17l').disabled]"); O.evaluate("zurueck14()"); zu = O.evaluate("!wahl17&&$('wahl17k').hidden") if False else O.evaluate("$('wahl17k').hidden&&!$('chat').classList.contains('w17')")
    pruef("N48.1", "Mehrere auswählen: über das Nachrichten-Menü, Tippen auf die Nachricht wählt aus statt das Menü zu öffnen, Alle an und ab, die Zurück-Taste beendet es", all(g) and s1 == "1 ausgewählt" and s2 == "2 ausgewählt" and men and s3 == "5 ausgewählt" and s4 == ["Auswählen", True] and zu, f"{g} {s1} {s2} {men} {s3} {s4} {zu}")
    def waehl(P, *n): P.evaluate("$('msgs').querySelector('.wl17')||0"); P.evaluate("msgTap({target:document.querySelectorAll('#msgs .msg')[%d]})" % n[0]); P.click("#mehr17"); P.wait_for_timeout(200); [tipp(P, i) for i in n[1:]]
    J.evaluate("home()"); waehl(O, 0, 3); O.click("#wahl17w"); O.wait_for_selector("#cardpick:not([hidden])"); O.wait_for_timeout(300); bild(O, "12-weiterleiten"); O.locator("#cplist .mrow", has_text="Jonas").click(); w1 = warte(J, "chatMsgs(%r).then(l=>l.map(x=>x.text).join('|')==='Eins von Mara|Vier von mir')" % io, 40)
    O.evaluate("chat(%r)" % ih); O.wait_for_timeout(900); waehl(O, 0, 1); O.click("#wahl17l"); O.wait_for_timeout(800); l1 = dbn(O, ih); un = O.inner_text("#undo15"); O.click("#undo15 button"); O.wait_for_timeout(1000); l2 = dbn(O, ih); lh = dbn(H, io)
    waehl(O, 1, 3, 4); O.click("#wahl17l"); O.wait_for_timeout(400); fw = O.inner_text("#fen14"); bild(O, "13-fuer-alle"); O.click("#fen14 .nkr16"); fa = warte(H, "chatMsgs(%r).then(l=>l.map(x=>x.text).join('|')==='Eins von Mara|Drei von Mara')" % io, 40) and dbn(O, ih) == 2
    pruef("N48.2", "Mehrere weiterleiten in der richtigen Reihenfolge. Löschen nur bei mir mit Rückgängig, nur eigene Nachrichten auch für alle", w1 and l1 == 3 and "2 Nachrichten gelöscht" in un and l2 == 5 and lh == 5 and "Für alle löschen" in fw and "Nur bei mir löschen" in fw and fa, f"{w1} {l1} {un!r} {l2} {lh} {fw!r} {fa}")
    # ---------- N49 Chat-Schloss ----------
    kopf(O, ih); O.click("#cs17"); O.wait_for_timeout(300); bild(O, "20-sperren"); O.locator("#fen14 .z14", has_text="Eigene PIN für jeden").click(); pin(O, "111111", "111111"); e1 = O.inner_text("#error"); pin(O, "4826", "4826"); an = O.evaluate("[clAn17(%r),me.cl.a,$('cs17s').textContent]" % ih); O.evaluate("home()"); O.wait_for_timeout(700)
    li = O.evaluate("[$('chats').innerText.includes('Mara'),!$('lockrow').hidden,$('lockrow').innerText.replace(/\\s+/g,' ').trim(),$('contacts').innerText.includes('Eins')||$('contacts').innerText.includes('Drei')]"); bild(O, "21-liste")
    O.fill("#q", "Drei von"); O.wait_for_timeout(900); su = O.evaluate("[$('msghits').hidden,$('msghitlist').innerText]"); O.fill("#q", ""); O.wait_for_timeout(400); roh = O.evaluate("JSON.stringify(me.cl)"); klar = O.evaluate("localStorage.getItem(STORE)")
    pruef("N49.1", "Chat sperren: verschwindet aus Liste, Suche und Vorschau, es bleibt nur „Gesperrte Chats“ mit Anzahl. Zu einfache PINs werden abgelehnt, die PIN steht nirgends im Klartext", "zu leicht" in e1 and an == [True, 1, "An"] and li == [False, True, "Gesperrte Chats 1", False] and su[0] and "4826" not in roh and '"cl"' not in klar, f"{e1!r} {an} {li} {su} {roh[:200]}")
    sag(H, "Neu und geheim"); un1 = warte(O, "$('lockrow').innerText.includes('neu')", 40); leck = O.evaluate("document.body.innerText.includes('geheim')")
    kopf(O, ij); O.click("#cs17"); O.wait_for_timeout(300); pin(O, "4826", "4826"); e2 = O.inner_text("#error"); pin(O, "7391", "7391"); O.evaluate("home()"); O.wait_for_timeout(500)
    O.click("#lockrow"); O.wait_for_timeout(300); fn = O.inner_text("#fen14"); bild(O, "22-pin"); pin(O, "9999"); e3 = O.inner_text("#error"); nz = O.evaluate("!open"); pin(O, "4826"); warte(O, "!!open", 10); wer = O.evaluate("open&&open.id"); O.evaluate("home()"); O.wait_for_timeout(500); O.evaluate("void chat(%r).catch(()=>{})" % ih); O.wait_for_selector("#clp17"); pin(O, "7391"); falsch = O.evaluate("!open"); O.evaluate("fensterZu14()"); O.wait_for_timeout(300); fe = O.inner_text("#error")
    pruef("N49.2", "Eigene PINs: jede öffnet nur ihren Chat, das Fenster nennt keinen Namen, doppelte PINs gehen nicht. Nach dem Verlassen ist der Chat wieder zu, auch von anderen Stellen aus", un1 and not leck and "gehört schon zu einem anderen" in e2 and "Mara" not in fn and "Jonas" not in fn and "Falsche PIN" in e3 and nz and wer == ih and falsch, f"{un1} {leck} {e2!r} {fn!r} {e3!r} {nz} {wer} {falsch} {fe!r}")
    O.evaluate("chat(%r).then(()=>home()).catch(()=>{});0" % ih) if False else None
    # Vergessen und Wechsel auf eine PIN, beides nur mit App-Passwort
    O.click("#lockrow"); O.wait_for_selector("#clp17"); O.locator("#fen14 button", has_text="PIN vergessen?").click(); pwf(O, "falsch-falsch"); vf = O.evaluate("!!$('pwf17')"); pwf(O, PW); O.wait_for_timeout(300); fv = O.inner_text("#fen14"); O.locator("#fen14 .z14", has_text="Jonas").click(); pin(O, "5264", "5264"); O.click("#lockrow"); pin(O, "5264"); warte(O, "!!open", 10); vw = O.evaluate("open&&open.id"); O.evaluate("home();tab('settings');page('security')"); O.wait_for_timeout(500); bild(O, "23-sicherheit"); s0 = O.inner_text("#cl17s"); O.click("#cl17"); O.wait_for_timeout(300); bild(O, "24-verwalten")
    O.locator("#fen14 .z14", has_text="Eine PIN für alle").click(); pwf(O, PW); pin(O, "8305", "8305"); s1 = O.inner_text("#cl17s"); O.evaluate("tab('chats')"); O.wait_for_timeout(400); O.click("#lockrow"); pin(O, "4826"); alt = O.evaluate("!!$('clp17')"); pin(O, "8305"); O.wait_for_timeout(400); auf = O.evaluate("[$('chats').innerText.includes('Mara')&&$('chats').innerText.includes('Jonas'),$('lockrow').innerText.trim()]"); bild(O, "25-offen"); O.locator("#chats .contact", has_text="Mara").click(); warte(O, "!!open", 10); O.wait_for_timeout(500); O.evaluate("home()"); O.wait_for_timeout(600); da = O.evaluate("$('chats').innerText.includes('Mara')"); O.click("#lockrow"); O.wait_for_timeout(300); zu = O.evaluate("!$('chats').innerText.includes('Mara')")
    pruef("N49.3", "PIN vergessen und Wechsel auf eine PIN für alle gehen nur mit dem App-Passwort. Danach öffnet eine PIN alle gesperrten Chats, die alten gelten nicht mehr", vf and "Für welchen Chat" in fv and vw == ij and s0 == "Eigene PINs" and s1 == "Eine PIN" and alt and auf == [True, "Alle Chats"] and da and zu, f"{vf} {fv!r} {vw} {s0} {s1} {alt} {auf} {da} {zu}")
    kopfp = O.evaluate("void chat(%r).then(()=>info(true)).catch(()=>{})" % ih); pin(O, "8305"); O.wait_for_timeout(600); O.click("#cs17"); O.wait_for_timeout(300); bild(O, "26-schloss"); O.locator("#fen14 .z14", has_text="Sperre aufheben").click(); pwf(O, PW); frei = O.evaluate("[clAn17(%r),$('cs17s').textContent]" % ih); O.evaluate("home();lock()"); O.wait_for_timeout(1500); O.fill("#pin", PW); O.evaluate("$('unlock').requestSubmit()"); warte(O, "!!priv&&!$('home').hidden", 40); O.wait_for_timeout(700); nl = O.evaluate("[$('chats').innerText.includes('Mara'),$('chats').innerText.includes('Jonas'),$('lockrow').innerText.replace(/\\s+/g,' ').trim()]")
    O.click("#lockrow"); O.wait_for_selector("#clp17"); fk = []
    for k in range(5):
        if O.evaluate("!$('clp17')"): break
        O.fill("#clp17", "26%02d" % (k + 40)); O.evaluate("document.querySelector('#fen14 .pw17').requestSubmit()"); O.wait_for_timeout(1500)
    sp = warte(O, "!$('lock').hidden&&!priv", 20); O.wait_for_timeout(500); O.fill("#pin", PW); O.evaluate("$('unlock').requestSubmit()"); warte(O, "!!priv&&!$('home').hidden", 40)
    pruef("N49.4", "Sperre aufheben braucht das Passwort, das Schloss übersteht einen Neustart, fünf falsche PINs sperren die ganze App", frei == [False, "Aus"] and nl == [True, False, "Gesperrte Chats 1"] and sp, f"{frei} {nl} {sp}")
    # ---------- N50 Kontakt auf Zeit ----------
    H.evaluate("chat(%r)" % io); kopf(O, ih); O.click("#kz17"); O.wait_for_timeout(300); fz = O.inner_text("#fen14"); O.locator("#fen14 .z14", has_text="1 Woche").click(); bild(O, "30-auf-zeit"); O.click("#fen14 .nka16"); O.wait_for_timeout(400); z1 = O.inner_text("#kz17s"); O.evaluate("info(false)"); O.wait_for_timeout(600); z2 = O.inner_text("#peersub"); bild(O, "31-chat-kopf")
    O.evaluate("me.kzeit[%r].t=Date.now()+1500;save()" % ih); wegz = warte(O, "!open&&weg17(%r)" % ih, 20); O.wait_for_timeout(500); nz = dbn(O, ih); to = O.inner_text("#toast"); sag(H, "Bist du noch da?"); az = warte(O, "!!(me.pending||{})[%r]&&!(me.kzeit||{})[%r]" % (ih, ih), 40)
    pruef("N50.1", "Kontakt auf Zeit: Frist wählbar, der Chat zeigt den Rest an, nach Ablauf sind Kontakt und Chat weg. Schreibt die Person danach, ist es eine Anfrage", all(x in fz for x in ("1 Tag", "1 Woche", "1 Monat", "nicht benachrichtigt")) and z1 == "Noch 7 Tage" and "Noch 7 Tage" in z2 and wegz and nz == 0 and "wie eingestellt gelöscht" in to and az, f"{fz!r} {z1} {z2} {wegz} {nz} {to!r} {az}")
    # ---------- N51 Höchster Schutz ----------
    ab = O.evaluate("[!!me.hs,setting('hideMsgs'),setting('decoy'),clKeys17().length]"); O.evaluate("me.readReceipts=true;delete me.preview;me.lockAfter='300';me.jitter=true;save();home();tab('settings');page('security')"); O.wait_for_timeout(500); O.click("#hs17"); O.wait_for_timeout(500); bild(O, "40-hoechster-aus"); O.locator("#s14in label.z14 input").click(); O.wait_for_timeout(700); bild(O, "41-hoechster-an")
    k = "['lockAfter','hideMsgs','preview','blockUnknown','readReceipts','typing','decoy','jitter'].map(x=>String(setting(x)??false)).join()"; v1 = O.evaluate(k + "+'|'+me.idleLock+'|'+$('hs17s').textContent"); ro = O.evaluate("[!!me.wipeAt,!!me.panicOn,(me.nk||[]).length]")
    O.locator("#s14in label.z14 input").click(); O.wait_for_selector("#pwf17"); O.evaluate("fensterZu14()"); O.wait_for_timeout(300); noch = O.evaluate("!!me.hs&&document.querySelector('#s14in label.z14 input').checked"); O.locator("#s14in label.z14 input").click(); pwf(O, PW); v2 = O.evaluate(k + "+'|'+(me.idleLock||'0')+'|'+$('hs17s').textContent+'|'+('preview' in me)")
    pruef("N51.1", "Höchster Schutz stellt alles auf einmal ein, schaltet nichts ein, was von selbst löscht, und stellt beim Ausschalten mit Passwort die vorherigen Einstellungen wieder her", ab[0] is False and v1 == "0,true,false,true,false,false,true,true|60|An" and ro == [False, False, 0] and noch and v2 == "300,false,true,false,true,false,false,true|0|Aus|false", f"{ab} {v1} {ro} {noch} {v2}")
    # Hell, große Schrift, Englisch
    if os.environ.get("BILD17"):
        O.evaluate("seiteWeg14();me.theme='light';me.font='130';save();look();home();tab('chats');chat(%r)" % ih); O.wait_for_timeout(900); bild(O, "50-hell-anfrage"); O.evaluate("$('reqok').click()"); kopf(O, ih); bild(O, "51-hell-kontakt"); O.click("#kweg17"); bild(O, "52-hell-loeschen"); O.evaluate("fensterZu14();fortSetz(%r);info(false)" % ih); bild(O, "53-hell-id-weg"); O.evaluate("home();tab('settings');page('security');hsSeite()"); bild(O, "54-hell-schutz")
    for V in (O, H, J): V.context.close()
    # ---------- N52 Zusammenspiel: Notfallschutz, gemeinsame Gruppe, Hintergrund ----------
    db("with x as (delete from public.rate_log returning 1) select count(*) from x")  # Bremse für neue IDs pro Stunde: hier kommen alle Geräte von einer Adresse
    def paar(X, Y, ix, iy):
        X.evaluate("home();addContact(%r)" % iy); Y.evaluate("home();addContact(%r)" % ix); gegenseitig_pruefen(X, Y, ix, iy)
        return warte(X, "gut16(%r)" % iy, 60) and warte(Y, "gut16(%r)" % ix, 60)
    def helfer(X, Y, ix, iy):
        X.evaluate("nkSeite()"); X.locator("#s14in .z14", has_text="Kontakt hinzufügen").click(); X.locator("#fen14 .z14", has_text=iy).click(); warte(Y, "!!(me.nkAsk||{})[%r]" % ix, 40); Y.evaluate("chat(%r)" % ix); Y.wait_for_selector("#fen14 .nka16"); Y.click("#fen14 .nka16"); warte(X, "me.nk.find(k=>k.id===%r).st==='yes'" % iy, 40)
        X.evaluate("nkSeite()"); X.locator("#s14in .z14", has_text=iy).click(); X.wait_for_selector("#s14in .nkc16", timeout=30000); X.evaluate("seiteWeg14()"); Y.evaluate("home()")
    _, O = browser(b, "O"); io = anlegen(O); _, H = browser(b, "H"); ih = anlegen(H); g = [paar(O, H, io, ih)]
    for P in (O, H): P.evaluate("rgEnde16();home()")
    helfer(O, H, io, ih); O.evaluate("hrSpeichern({l:[%r],t:'Bitte ruf mich an',c:'hilfe-44x'})" % ih); hr = warte(H, "!!(me.hrFrom||{})[%r]" % io, 40) and warte(O, "me.hr.l[%r].ok===1" % ih, 40)
    O.evaluate("seiteWeg14();fensterZu14();chat(%r)" % ih); O.wait_for_timeout(600); gid = O.evaluate("(async()=>{const g=randomId();me.groups={...me.groups,[g]:{name:'Verein',members:[me.id,%r]}};save();list();await chat(g);await post(open,'Gruppe „Verein“ erstellt');return g})()" % ih); warte(H, "!!(me.groups||{})[%r]" % gid, 40)
    H.evaluate("chat(%r).then(()=>info(true))" % io); H.wait_for_timeout(900); H.click("#kweg17"); H.wait_for_timeout(300); f = H.inner_text("#fen14"); H.click("#fen14 .nkr16"); w = warte(H, "!open&&weg17(%r)" % io, 30); nk = warte(O, "!(me.nk||[]).length", 40); slots = db("select count(*) from public.helper_slots")[0][0]
    pruef("N52.1", "Löscht ein Notfall-Kontakt mich, sagt seine App das vorher und ich werde informiert. Es bleibt kein toter Notfall-Platz zurück", all(g) and "Du bist Notfall-Kontakt von" in f and "nicht benachrichtigt" not in f and w and nk and slots == 0, f"{g} {f!r} {w} {nk} {slots}")
    O.evaluate("chat(%r)" % gid); O.wait_for_timeout(900); sag(O, "Hallo Verein"); a = warte(H, "chatMsgs(%r).then(l=>l.some(x=>x.text==='Hallo Verein'))" % gid, 40); keine = H.evaluate("!(me.pending||{})[%r]&&weg17(%r)" % (io, io)); H.evaluate("chat(%r)" % gid); H.wait_for_timeout(1200); sag(H, "Hallo zurück"); z = warte(O, "chatMsgs(%r).then(l=>l.some(x=>x.text==='Hallo zurück'))" % gid, 40)
    pruef("N52.2", "In einer gemeinsamen Gruppe schreiben beide nach dem Löschen des Kontakts normal weiter", a and keine and z, f"{a} {keine} {z}")
    H.evaluate("home()"); O.evaluate("home();lock()"); O.wait_for_timeout(1500); O.fill("#pin", "hilfe-44x"); O.evaluate("$('unlock').requestSubmit()"); ruf = warte(H, "!$('fen14').hidden&&$('fen14').innerText.includes('braucht Hilfe')", 60); H.wait_for_timeout(300); H.evaluate("fensterZu14()"); da = H.evaluate("[!!(me.pending||{})[%r],!weg17(%r)]" % (io, io))
    pruef("N52.3", "Ein stiller Hilferuf kommt auch von jemandem an, dessen Kontakt ich gelöscht habe", hr and ruf and da == [True, True], f"{hr} {ruf} {da}")
    # Gesperrte Gruppe schließt sich im Hintergrund, auch wenn die App selbst offen bleibt
    H.evaluate("me.lockAfter='-1';save();chat(%r).then(()=>info(true))" % gid); H.wait_for_timeout(900); H.click("#cs17"); H.wait_for_selector("#cln17"); H.fill("#cln17", "7204"); H.fill("#clw17", "7204"); H.evaluate("document.querySelector('#fen14 .pw17').requestSubmit()"); warte(H, "clAn17(%r)" % gid, 20)
    off = H.evaluate("!!open"); H.evaluate("Object.defineProperty(document,'hidden',{get:()=>true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))"); H.wait_for_timeout(600); H.evaluate("Object.defineProperty(document,'hidden',{get:()=>false,configurable:true});document.dispatchEvent(new Event('visibilitychange'))"); H.wait_for_timeout(800); zu = H.evaluate("[!open,!!priv,!clAuf.size,$('chats').innerText.includes('Verein')]"); H.evaluate("fillStars()"); H.wait_for_timeout(300)
    H.evaluate("removeGroup(%r)" % gid); H.wait_for_timeout(500); leer = H.evaluate("[!me.cl,$('lockrow').hidden]")
    pruef("N52.4", "Ein geöffneter gesperrter Chat schließt sich, sobald die App in den Hintergrund geht. Mit der Gruppe verschwindet auch ihre Sperre", off and zu == [True, True, True, False] and leer == [True, True], f"{off} {zu} {leer}")
    for V in (O, H): V.context.close()

    # ---------- N53 Version 1.8: Verifizierungs-Code ----------
    def ruhe18(): db("truncate public.rate_log")
    def duo18(n1, n2):
        """Zwei neue IDs, gegenseitig als Kontakt, Profil mit der Verifizierung offen."""
        ruhe18(); _, X = browser(b, n1); ix = anlegen(X); _, Y = browser(b, n2); iy = anlegen(Y); X.evaluate("addContact(%r)" % iy); Y.evaluate("addContact(%r)" % ix)
        for P, i in ((X, iy), (Y, ix)): P.evaluate("chat(%r)" % i); warte(P, "open&&open.keys&&!!open.keys[%r]" % i); P.evaluate("info(true)"); P.wait_for_selector("#vcin18")
        return X, Y, ix, iy
    def rein18(P, c): P.fill("#vcin18", c); P.evaluate("$('error').textContent=''"); P.evaluate("document.querySelector('.cof18').requestSubmit()")
    X, Y, ix, iy = duo18("X", "Y"); netz0 = len(NETZ)
    X.locator("#vc18 .z14", has_text="Code erstellen").click(); warte(X, "!!code18(%r)" % iy); c1 = X.evaluate("code18(%r).c" % iy); gezeigt = re.sub(r"\D", "", X.inner_text("#vc18 .cod18"))
    X.evaluate("codeWeg18(%r)" % iy); X.evaluate("codeNeu18(open)"); c2 = X.evaluate("code18(%r).c" % iy); X.evaluate("fillVerify()")
    pruef("N53.1", "Der Verifizierungs-Code hat 30 zufällige Ziffern, jeder neue ist ein anderer, und er gilt 24 Stunden", len(c1) == 30 and gezeigt == c1 and c1.isdigit() and c1 != c2 and 86300e3 < X.evaluate("code18(%r).exp-Date.now()" % iy) <= 864e5)
    X.evaluate("info(false)"); gesperrt = X.evaluate("post(open,'mein Code '+codeText18(code18(%r).c)).then(()=>'ging',e=>e.message)" % iy); offen0 = X.evaluate("post(open,'Hallo vorher').then(()=>post(open,'Und noch eine')).then(()=>'ging',e=>e.message)"); X.wait_for_timeout(2500); offen1 = Y.evaluate("chatMsgs(%r).then(l=>l.length)" % ix); X.evaluate("chatMsgs(%r).then(l=>delMsgs(l.map(x=>x.mid)))" % iy); X.evaluate("info(true)")
    pruef("N53.2", "Code und Prüf-Link lassen sich nicht in den Chat schicken, und vor der Verifizierung geht nur die eine erlaubte Text-Nachricht raus", "nicht im Chat" in gesperrt and offen0 != "ging" and offen1 <= 1, f"{gesperrt} {offen0} {offen1}")
    falsch18 = c2[:-1] + str((int(c2[-1]) + 1) % 10); rein18(Y, falsch18); ab1 = warte(Y, "$('error').textContent.includes('passt nicht')", 60); n1_ = X.evaluate("(code18(%r)||{}).n" % iy); keiner = X.evaluate("!(me.verified||{})[%r]" % iy) and Y.evaluate("!(me.verified||{})[%r]" % ix)
    rein18(Y, c2); beide = warte(X, "gut16(%r)" % iy, 60) and warte(Y, "gut16(%r)" % ix, 60); X.evaluate("info(false)"); Y.evaluate("info(false)"); X.wait_for_timeout(500); sag(X, "Nach dem Code"); da = warte(Y, "$('msgs').innerText.includes('Nach dem Code')")
    pruef("N53.3", "Ein falscher Code verifiziert niemanden. Der richtige verifiziert beide auf einmal, danach geht der Chat", ab1 and n1_ == 1 and keiner and beide and da, f"{ab1} {n1_} {keiner} {beide} {da}")
    gesendet = "".join(x[2] or "" for x in NETZ[netz0:]); pruef("N53.4", "Der Code geht nie über die Server, auch nicht als Teil, und liegt danach nicht mehr auf dem Gerät", not any(kommt_vor(gesendet, z) for z in (c2, c2[:15], " ".join(re.findall(".{5}", c2)))) and X.evaluate("!(me.vc18||{})[%r]" % iy))
    Y.evaluate("me.verified={};me.vby={};save()"); Y.evaluate("home();chat(%r)" % ix); Y.wait_for_timeout(700); Y.evaluate("info(true)"); Y.wait_for_timeout(500); rein18(Y, c2)
    pruef("N53.5", "Ein benutzter Code gilt kein zweites Mal", warte(Y, "$('error').textContent.includes('schon benutzt')", 60) and Y.evaluate("!(me.verified||{})[%r]" % ix), Y.inner_text("#error"))
    X.context.close(); Y.context.close(); X, Y, ix, iy = duo18("X2", "Y2"); X.evaluate("codeNeu18(open)"); c3 = X.evaluate("code18(%r).c" % iy)
    for k in range(5): rein18(Y, "".join(secrets.choice("0123456789") for _ in range(30))); warte(Y, "$('error').textContent.includes('passt nicht')", 60); Y.wait_for_timeout(300)
    tot = warte(X, "!code18(%r)" % iy, 30); rein18(Y, c3); pruef("N53.6", "Nach fünf falschen Eingaben ist der Code ungültig, auch der richtige geht dann nicht mehr", tot and warte(Y, "$('error').textContent.includes('abgelaufen')", 60) and not X.evaluate("gut16(%r)" % iy))
    # Mittelsmann: X sieht einen anderen Schlüssel von Y als den echten. Der richtige Code darf dann nicht passen.
    X.evaluate("codeNeu18(open)"); c4 = X.evaluate("code18(%r).c" % iy); X.evaluate("(()=>{const k=keyInfo;keyInfo=async(...a)=>{const r=await k(...a);return a[0]===%r?{...r,hi:r.hi.slice(1)+'0',ho:r.ho.slice(1)+'0'}:r}})()" % iy); rein18(Y, c4)
    pruef("N53.7", "Hat jemand die Schlüssel ausgetauscht, passt auch der richtige Code nicht, und niemand wird verifiziert", warte(Y, "$('error').textContent.includes('passt nicht')", 60) and not X.evaluate("gut16(%r)" % iy) and not Y.evaluate("gut16(%r)" % ix)); X.context.close(); Y.context.close()

    # ---------- N54 Einmal ansehen: Fotos und Videos ----------
    ruhe18(); _, X = browser(b, "X4"); ix = anlegen(X); _, Y = browser(b, "Y4"); iy = anlegen(Y); X.evaluate("addContact(%r)" % iy); Y.evaluate("addContact(%r)" % ix); gegenseitig_pruefen(X, Y, ix, iy); warte(X, "gut16(%r)" % iy); warte(Y, "gut16(%r)" % ix)
    X.evaluate("home();chat(%r)" % iy); Y.evaluate("home();chat(%r)" % ix); X.wait_for_timeout(900)
    EIN = "[...document.querySelectorAll('#msgs .once.ready')].at(-1)"; BILD18 = "(()=>{const c=document.createElement('canvas');c.width=400;c.height=300;const g=c.getContext('2d');g.fillStyle='#c33';g.fillRect(0,0,400,300);return c.toDataURL('image/jpeg')})()"
    def foto18(): X.evaluate("photoShow(open,[%s],true)" % BILD18); X.wait_for_timeout(300); X.click("#ppgo"); return warte(Y, "!!%s" % EIN, 60)
    k1 = foto18(); mid = Y.evaluate("[...open.bubbles.values()].filter(e=>isOnce(e.rec)).at(-1).rec.mid"); Y.evaluate("%s.click()" % EIN); auf18 = warte(Y, "!$('viewer').hidden", 20); schon = Y.evaluate("getMsg(%r).then(r=>jpgOk(onceOf(r.text).p||''))" % mid)
    Y.evaluate("flushSave()"); Y.reload(); Y.wait_for_timeout(1200); Y.fill("#pin", PW); Y.evaluate("$('unlock').requestSubmit()"); Y.wait_for_selector("#home:not([hidden])", timeout=60000); Y.evaluate("chat(%r)" % ix); Y.wait_for_timeout(1200)
    pruef("N54.1", "Einmal-Foto: Schon beim Öffnen ist es gelöscht. Neu laden mitten beim Ansehen zeigt es nicht noch einmal", k1 and auf18 and not schon and Y.evaluate("!%s" % EIN) and Y.evaluate("getMsg(%r).then(r=>!r||!jpgOk(onceOf(r.text).p||''))" % mid), f"{k1} {auf18} {schon}")
    X.evaluate("""(async()=>{const c=document.createElement('canvas');c.width=320;c.height=240;const g=c.getContext('2d'),st=c.captureStream(25),r=new MediaRecorder(st,{mimeType:'video/webm;codecs=vp8'}),p=[];r.ondataavailable=e=>p.push(e.data);r.start();const t0=Date.now();
      await new Promise(ok=>{const f=()=>{g.fillStyle='hsl('+(Date.now()-t0)/8+',80%,50%)';g.fillRect(0,0,320,240);Date.now()-t0<2200?requestAnimationFrame(f):ok()};f()});const s=new Promise(o=>r.onstop=o);r.stop();await s;const d=new DataTransfer();d.items.add(new File(p,'v.webm',{type:'video/webm'}));$('vfile').files=d.files;$('vfile').onchange()})()"""); X.wait_for_selector("#vidprev:not([hidden])", timeout=20000); X.wait_for_timeout(800)
    X.evaluate("$('vpone').checked=true;$('vpone').onchange()"); X.click("#vpgo"); k2 = warte(Y, "!!%s" % EIN, 90); vm = Y.evaluate("[...open.bubbles.values()].filter(e=>isOnce(e.rec)).at(-1).rec.mid") if k2 else ""; vorher = Y.evaluate("bigGet('v',%r).then(x=>!!x)" % vm); kein = Y.evaluate("![...document.querySelectorAll('#msgs .msg')].at(-1).querySelector('img,video')")
    Y.evaluate("%s.click()" % EIN); lauf18 = warte(Y, "!$('vplay').hidden&&$('vyv').videoWidth>0", 30); weg18 = Y.evaluate("bigGet('v',%r).then(x=>!x)" % vm); Y.evaluate("vidClose()"); Y.wait_for_timeout(500)
    pruef("N54.2", "Einmal-Video: ohne Vorschaubild im Chat, einmal abspielbar, beim Öffnen sind die Daten schon gelöscht, danach nicht mehr antippbar", k2 and vorher and kein and lauf18 and weg18 and Y.evaluate("!%s" % EIN), f"{k2} {vorher} {kein} {lauf18} {weg18}")
    pruef("N54.3", "Der Absender sieht, dass es geöffnet wurde, und hat selbst keine Kopie", warte(X, "[...document.querySelectorAll('#msgs .once')].filter(x=>/^(?!.*noch nicht).*geöffnet/is.test(x.innerText)).length===2", 40) and X.evaluate("Promise.all([...open.bubbles.values()].filter(e=>isOnce(e.rec)).map(e=>bigGet('v',e.rec.mid))).then(l=>l.every(x=>!x))"), str(blasen(X)))

    # ---------- N55 Alle Emojis, Foto zuschneiden, Aufnahme anhalten ----------
    sag(X, "Reagier mal"); warte(Y, "$('msgs').innerText.includes('Reagier mal')"); Y.wait_for_timeout(500); Y.evaluate("msgTap({target:[...document.querySelectorAll('#msgs .msg')].at(-1)})"); Y.wait_for_timeout(300); Y.click("#mehr18"); Y.wait_for_timeout(300); Y.fill(".emos18", "rakete"); Y.wait_for_timeout(300); treffer = Y.evaluate("[...document.querySelectorAll('.emof18 button')].map(x=>x.textContent)")
    Y.locator(".emof18 button", has_text="🚀").first.click(); re18 = warte(X, "[...document.querySelectorAll('#msgs .msg')].at(-1).innerText.includes('🚀')", 40)
    pruef("N55.1", "Reaktion mit jedem Emoji: Suche findet es, es kommt an und steht unter „Zuletzt verwendet“", "🚀" in treffer and re18 and Y.evaluate("me.emo[0]==='🚀'"), str(treffer[:5]))
    pruef("N55.2", "Als Reaktion zählt nur ein einzelnes Emoji, keine Texte und keine Zeichen der App", Y.evaluate("['a','12','😀😀','<b>','',' ',EDIT,PART,TYPE,VOTE,'x'.repeat(40)].every(x=>!emoOk18(x))&&['😀','👍🏽','🇩🇪','👨‍👩‍👧','❤️'].every(emoOk18)"))
    X.evaluate("photoShow(open,[%s],false)" % BILD18); X.wait_for_timeout(400); X.click("#ppcut"); X.wait_for_timeout(400); X.locator("#photoprev button", has_text="1:1").first.click(); X.wait_for_timeout(200); X.click("#ppcutok"); X.wait_for_timeout(500); gr = X.evaluate("(async()=>{const i=new Image();i.src=photoNow.urls[0];await i.decode();return [i.naturalWidth,i.naturalHeight]})()"); X.click("#ppgo"); fk = warte(Y, "!!document.querySelector('#msgs .msg:last-of-type img')", 40)
    pruef("N55.3", "Foto zuschneiden auf 1:1 macht es wirklich quadratisch, und genau dieses Bild geht raus", abs(gr[0] - gr[1]) <= 2 and gr[0] < 400 and fk, f"{gr} {fk}")
    X.evaluate("navigator.mediaDevices.getUserMedia=async()=>{const a=new AudioContext(),o=a.createOscillator(),d=a.createMediaStreamDestination();o.connect(d);o.start();return d.stream}")
    X.evaluate("recStart()"); warte(X, "!!recNow"); X.wait_for_timeout(1500); X.click("#recp"); X.wait_for_timeout(300); z1 = X.evaluate("zeit18(recNow)"); X.wait_for_timeout(1200); z2 = X.evaluate("zeit18(recNow)"); X.click("#rech"); hoer = warte(X, "!!hoer18&&hoer18.currentTime>0", 15); laut = X.evaluate("ton18(recNow)"); X.evaluate("hoerAus18()"); X.click("#recp"); X.wait_for_timeout(1300); X.click("#recp"); X.wait_for_timeout(300); z3 = X.evaluate("zeit18(recNow)"); fin = X.evaluate("ton18(recNow)"); X.click("#recgo")
    ton = warte(Y, "!!document.querySelector('#msgs .msg.voice')", 60); glei = Y.evaluate("t=>{const r=[...open.bubbles.values()].filter(e=>e.rec.text.startsWith(VOICE)).at(-1).rec;return r.text.slice(VOICE.length)===t}", fin) if ton else False
    pruef("N55.4", "Aufnahme anhalten, anhören, weiter aufnehmen, senden: Die Pause zählt nicht mit, und es kommt genau die Fassung an, die man anhören konnte", abs(z1 - z2) < 5 and hoer and z3 > z2 + 900 and len(fin) > len(laut) and ton and glei, f"{z1} {z2} {hoer} {z3} {ton} {glei}")
    pruef("N55.5", "„Stimme verstellen“ ist bei neuen IDs aus", X.evaluate("!setting('disguise')"))

    # ---------- N56 Gesperrte ID ----------
    sidx = X.evaluate("mySid"); db("select public.id_sperren(%s,'Test')" % ("'" + sidx + "'")); X.evaluate("pull().catch(()=>{})"); sp = warte(X, "!$('sperr18').hidden", 40); sptext = X.inner_text("#sperr18"); X.click("#sp18chat"); X.evaluate("chat(%r)" % iy); X.wait_for_timeout(600); sen = X.evaluate("post(open,'trotzdem').then(()=>'ging',e=>e.message)"); les = X.evaluate("$('msgs').innerText.includes('Reagier mal')")
    pruef("N56.1", "Gesperrte ID: Die App sagt es deutlich, der Verlauf bleibt lesbar, senden geht nicht mehr", sp and "gesperrt" in sptext and "gesperrt" in sen and les, f"{sp} {sen} {les}")
    db("select public.id_entsperren(%s)" % ("'" + sidx + "'")); X.evaluate("gesA18=false") if X.evaluate("typeof gesA18==='undefined'") else None; X.evaluate("pull().catch(()=>{})"); fr = warte(X, "!gesA18", 40); X.evaluate("home();chat(%r)" % iy); X.wait_for_timeout(600); sag(X, "Wieder frei"); pruef("N56.2", "Nach dem Entsperren geht alles wieder, ohne neu anzufangen", fr and warte(Y, "$('msgs').innerText.includes('Wieder frei')", 40)); X.context.close(); Y.context.close()

    # ---------- N57 Geführte Einrichtung „Höchster Schutz“ ----------
    ruhe18(); _, X = browser(b, "X7"); X.goto(URL); X.click("#start"); X.click("#sugo"); X.fill("#pin1", PW); X.fill("#pin2", PW); X.click("#create .main"); X.wait_for_selector("#home:not([hidden])", timeout=90000); X.click("#wgo"); X.wait_for_timeout(300); wahl = X.inner_text("#s14in"); X.click("#s14go"); X.wait_for_timeout(200); tit = []; ueber = []
    for k in range(6): tit.append(X.inner_text("#s14in h1")); ueber.append(X.evaluate("document.documentElement.scrollWidth<=innerWidth")); X.click("#s14go"); X.wait_for_timeout(200)
    ende18 = X.inner_text("#s14in h1"); pruef("N57.1", "Höchster Schutz in sechs Schritten: Danach sind alle Einstellungen dafür an, Selbstlöschen bleibt aus, solange man es nicht wählt", "Wie möchtest" in wahl and len(set(tit)) == 6 and all(ueber) and "eingerichtet" in ende18 and X.evaluate("!!me.hs&&hsVoll()&&String(setting('defTtl'))==='0'&&setting('decoy')&&setting('hideMsgs')&&setting('disguise')&&setting('newDevWarn')"), f"{tit} {ende18}")
    X.evaluate("seiteWeg14();home();tab('settings');page('security');hsSeite()"); X.wait_for_timeout(400); hsaus = "Höchster Schutz" in X.inner_text("body"); X.evaluate("seiteWeg14()")
    pruef("N57.2", "Alle Erklärseiten zum Notfallschutz öffnen sich mit Schritten und „Gut zu wissen“", hsaus and all(X.evaluate("k=>{er18(k);const t=$('s14in').innerText;seiteWeg14();return t.includes('Gut zu wissen')&&t.length>150}", k) for k in ("nk", "code", "hr", "fp", "ng")))

    # ---------- N58 Aussehen: Kontrast, schmale Geräte, Rechner weg ----------
    KON18 = """()=>{const L=c=>{const f=c.map(x=>{x/=255;return x<=.03928?x/12.92:((x+.055)/1.055)**2.4});return .2126*f[0]+.7152*f[1]+.0722*f[2]},r=[],Z=s=>(s.match(/rgba?\\([^)]+\\)/g)||[]).map(x=>x.match(/[\\d.]+/g).map(Number)),alt=[me.theme,me.accent];
      const farben=[...document.querySelectorAll('[data-sel=accent] option,[data-seg=accent] button')].map(o=>o.value||o.dataset.v).filter(Boolean);const F=[...new Set([...farben,'green','blue','violet','orange','pink','teal','white'])];
      for(const t of ['light','dark','oled'])for(const a of F){me.theme=t;me.accent=a;look();const d=document.createElement('div');d.className='msg me';$('msgs').append(d);const c=getComputedStyle(d),bg=c.backgroundImage==='none'?Z(c.backgroundColor):Z(c.backgroundImage),f=Z(c.color)[0];
        for(const b of bg){const x=L(f.slice(0,3)),y=L(b.slice(0,3));r.push([t,a,+((Math.max(x,y)+.05)/(Math.min(x,y)+.05)).toFixed(2)])}d.remove()}me.theme=alt[0];me.accent=alt[1];look();return r}"""
    kon = X.evaluate(KON18); pruef("N58.1", "Eigene Nachrichten sind in allen Farben und Designs gut lesbar (Kontrast mindestens 4,5)", len(kon) >= 21 and min(k[2] for k in kon) >= 4.5, str(sorted(kon, key=lambda k: k[2])[:4]))
    SEITEN = "['main',...new Set([...document.querySelectorAll('[data-page]')].map(p=>p.dataset.page))]"; X.set_viewport_size({"width": 320, "height": 640}); X.evaluate("me.font='130';look();home();tab('settings')")
    breit = X.evaluate("async()=>{const r=[];for(const p of %s){page(p);await new Promise(o=>setTimeout(o,650));if(document.documentElement.scrollWidth>innerWidth+1)r.push(p);for(const e of document.querySelectorAll('[data-page=\"'+p+'\"] *')){const q=e.getBoundingClientRect();if(q.width&&q.right>innerWidth+2&&getComputedStyle(e).position!=='absolute'&&!e.closest('[hidden],svg')){r.push(p+':'+(e.id||e.className||e.tagName)+' '+Math.round(q.right));break}}}return r}" % SEITEN)
    pruef("N58.2", "Bei 320 Punkten Breite und Schrift 130 % ragt auf keiner Einstellungsseite etwas aus dem Bild", not breit, str(breit)[:300]); X.set_viewport_size({"width": 390, "height": 844}); X.evaluate("me.font='100';look()")
    txt = X.evaluate("async()=>{const t=[];for(const p of %s){page(p);await new Promise(o=>setTimeout(o,30));t.push(document.body.innerText)}for(const k of ['nk','code','hr','fp','ng']){er18(k);t.push($('s14in').innerText);seiteWeg14()}fpSeite();t.push($('s14in').innerText);hrSeite();t.push($('s14in').innerText);seiteWeg14();for(let i=0;i<5;i++){rundgang16(i);t.push($('s14in').innerText)}rgEnde16();return t.join('\\n')}" % SEITEN)
    pruef("N58.3", "Der Rechner kommt nirgends mehr vor, und es steht überall 1.9", not re.search(r"[Rr]echner|geheime Rechnung|Tarnmodus|Version 1\.8|Testversion", txt) and "1.9" in txt and "calc" not in X.evaluate("[...$('qmode').options].map(o=>o.value).join()"), str(re.findall(r".*(?:echner|Rechnung|Tarnmodus|Version 1\.8|Testversion).*", txt)[:4]))
    such = X.evaluate("suchListe().filter(x=>/rechner|tarnung als/i.test(x.t+' '+x.w)).map(x=>x.t)"); pruef("N58.4", "Auch die Suche in den Einstellungen kennt ihn nicht mehr, dafür das Ablenk-Passwort", not such and X.evaluate("suchListe().some(x=>/ablenk/i.test(x.t+' '+x.w))"), str(such))

    # ---------- N59 Veränderte sw.js sperrt die App ----------
    X.evaluate("swBadHash='ff';swSperr18()"); X.wait_for_timeout(1500); X.evaluate("swSperr18()"); pruef("N59.1", "Ist der Update-Schutz verändert, sperrt sich die ganze App hinter einem Hinweis", X.is_visible("#swalarm") and X.evaluate("['lock','home','chat','intro','setup'].every(i=>$(i).inert)&&!priv")); X.context.close()

    # ---------- N60 Ungelesene Chats (Version 1.9) ----------
    ruhe18(); _, X = browser(b, "X9"); ix = anlegen(X); _, Y = browser(b, "Y9"); iy = anlegen(Y); _, Z_ = browser(b, "Z9"); iz = anlegen(Z_)
    for P, i in ((Y, iy), (Z_, iz)): X.evaluate("home();addContact(%r)" % i); P.evaluate("addContact(%r)" % ix); gegenseitig_pruefen(X, P, ix, i); warte(X, "gut16(%r)" % i); warte(P, "gut16(%r)" % ix)
    X.evaluate("home();tab('chats')")
    for P, t in ((Y, "Eins"), (Y, "Zwei"), (Z_, "Drei")): P.evaluate("info(false)"); P.evaluate("chat(%r)" % ix); P.wait_for_timeout(400); sag(P, t)
    warte(X, "Object.values(me.unread||{}).reduce((a,b)=>a+(+b||0),0)>=3||document.querySelectorAll('#chats .unread,#chats .neu19,#chats [data-neu]').length>=2", 40); X.wait_for_timeout(500); vor = X.evaluate("$('chats').innerHTML"); lt = X.inner_text("#chats"); X.evaluate("chat(%r)" % iy); X.wait_for_timeout(900); X.evaluate("home()"); X.wait_for_timeout(500); nach = X.evaluate("$('chats').innerHTML")
    pruef("N60.1", "Neue Nachrichten sind in der Chatliste gezählt und hervorgehoben, nach dem Lesen nicht mehr", "2" in lt and vor != nach and X.evaluate("getComputedStyle([...document.querySelectorAll('#chats .swipe,#chats .z14,#chats button')][0]).display!=='none'"), lt[:200]); X.context.close(); Y.context.close(); Z_.context.close()

    # ---------- N10 Falsches Passwort und Notfall-Code ----------
    A.evaluate("home()"); A.evaluate("tab('settings')"); A.evaluate("page('notfall')"); A.wait_for_timeout(300); A.evaluate("$('panicbox').open=true")
    A.fill("#panicpw", PW); A.fill("#panic1", "999999"); A.evaluate("$('panicform').requestSubmit()"); A.wait_for_timeout(4000)
    A.evaluate("lock()"); A.wait_for_timeout(2000)
    A.fill("#pin", "falsch-falsch"); A.click("#unlock .main"); A.wait_for_timeout(3000)
    pruef("N10.1", "Mit falschem Passwort bleibt die App gesperrt", A.is_visible("#lock") and not A.is_visible("#home"))
    A.fill("#pin", "999999"); A.click("#unlock .main"); A.wait_for_timeout(6000)
    rest = A.evaluate(GERAET_DUMP)
    pruef("N10.2", "Der Notfall-Code löscht alles auf dem Gerät (Speicher und Nachrichten-Datenbank)",
          A.evaluate("!localStorage.getItem(STORE)") and not kommt_vor(rest, geheim) and ida not in rest)

    # ---------- N41 Speichern im Moment des Sperrens oder Leerens ----------
    _, L = browser(b, "L"); anlegen(L); L.evaluate("me.nick={X:'KLARTEXT-Name'};save();flushSave()"); L.wait_for_timeout(300)
    offen = L.evaluate("(()=>{lock();save();flushSave();const s=localStorage.getItem(STORE);return [s.includes('KLARTEXT-Name'),s.includes('vault'),'contacts' in JSON.parse(s)]})()"); L.wait_for_timeout(1500)
    L.fill("#pin", PW); L.evaluate("$('unlock').requestSubmit()"); L.wait_for_selector("#home:not([hidden])", timeout=60000); heil = L.evaluate("me.nick.X==='KLARTEXT-Name'"); sofort = L.evaluate("(()=>{panicWipe();save();flushSave();return localStorage.getItem(STORE)===null})()")
    pruef("N41.1", "Speichert die App genau beim Sperren, bleibt alles verschlüsselt. Beim Notfall-Löschen ist der Speicher sofort leer und bleibt es", offen == [False, True, False] and heil and sofort and warte(L, "!me||!me.id", 20), f"{offen} {heil} {sofort}"); L.context.close()

    pruef("N0.1", "Keine Programmfehler im Browser während des Tests", not FEHLER, "; ".join(FEHLER)[:300])
    b.close()

srv.shutdown(); shutil.rmtree(WEB, ignore_errors=True); ST.stop()
ok = sum(1 for e in ERG if e[2])
with open(os.path.join(HIER, "bericht_app.md"), "w", encoding="utf-8") as f:
    f.write("# onemessagesecret: Nachweis App\n\n")
    f.write(f"Geprüfte Datei: index.html, SHA-256 {hashlib.sha256(open(os.path.join(APP, 'index.html'), 'rb').read()).hexdigest()}\n\n")
    f.write(f"Zeit: {time.strftime('%Y-%m-%d %H:%M')}  \nErgebnis: {ok} von {len(ERG)} bestanden\n\n| Nr | Aussage | Ergebnis |\n|---|---|---|\n")
    for nr, a, o, i in ERG: f.write(f"| {nr} | {a} | {'bestanden' if o else 'FEHLER ' + i} |\n")
    if HINWEISE: f.write("\nHinweise (keine Prüfung):\n\n" + "".join(f"- {h}\n" for h in HINWEISE))
print(f"\nErgebnis: {ok} von {len(ERG)} bestanden")
sys.exit(0 if ok == len(ERG) else 1)
