#!/usr/bin/env python3
"""App onemessagesecret Version 1.0 (Build 1) aus One Message 1.25 (Build 85).
Aufruf: build_app.py <index.html 1.25> <sw.js neu> <ziel-ordner> <supabase-url> <publishable-key>"""
import sys, re, hashlib, base64, os, json
src, swp, out, SUPA, KEY = sys.argv[1:6]
NAME = "One Message Secret"
ACCOUNT = sys.argv[6] if len(sys.argv) > 6 else "onemessagesecret"   # GitHub-Konto, App liegt im Repository <konto>.github.io
assert re.fullmatch(r"[A-Za-z0-9-]{1,39}", ACCOUNT)
HOST = ACCOUNT.lower() + ".github.io"; REPO = f"https://github.com/{ACCOUNT}/{ACCOUNT}.github.io"
s = open(src, encoding="utf-8").read()
assert hashlib.sha256(s.encode()).hexdigest() == "aaa37b099ae9a271798a30660fdeda7e10d6ec7ac3d7af0580c13adb68fcbdd8", "falsche Basis (nicht 1.25)"
assert re.fullmatch(r"https://[a-z0-9]{20}\.supabase\.co", SUPA), "Supabase-Adresse?"
assert re.fullmatch(r"sb_publishable_[A-Za-z0-9_-]{20,80}", KEY), "Publishable Key?"
def once(old, new, n=1):
    global s
    c = s.count(old); assert c == n, f"{c}x statt {n}x: {old[:70]!r}"
    s = s.replace(old, new)

OLDSUPA = "https://tkhagpvximcmghrwuqdi.supabase.co"
# 1. Server
once(f'const URL_BASE="{OLDSUPA}/rest/v1/";', f'const URL_BASE="{SUPA}/rest/v1/";')
once(f'const PUSH_URL="{OLDSUPA}/functions/v1/notify";', f'const PUSH_URL="{SUPA}/functions/v1/notify";')
once('const KEY="sb_publishable_SXNazjf8mK1lHJEYtAHLDw_gEaJZCEd";', f'const KEY="{KEY}";')
once(f"connect-src {OLDSUPA} 'self'", f"connect-src {SUPA} 'self'")
assert OLDSUPA not in s and "tkhagpvximcmghrwuqdi" not in s
# 2. Adressen
once('const appUrl=()=>location.hostname==="onemessagechat.github.io"?location.origin+"/":location.origin+location.pathname;',
     f'const appUrl=()=>location.hostname==="{HOST}"?location.origin+"/":location.origin+location.pathname;')
once(r'/(^|\.)onemessagechat\.github\.io$/.test(u.hostname)', r'/(^|\.)' + HOST.replace('.', r'\.') + r'$/.test(u.hostname)')
once("https://github.com/OneMessageChat/OneMessage/blob/main/nachweis/pruefsummen.md", REPO + "/blob/main/nachweis/pruefsummen.md")
once("https://github.com/OneMessageChat/OneMessage/tree/main/nachweis", REPO + "/tree/main/nachweis")
assert "onemessagechat" not in s.lower()
# 3. Name
once('const RESERVED=["kundendienst","kundenservice","kundensupport","onemessage","supportteam"];',
     'const RESERVED=["kundendienst","kundenservice","kundensupport","onemessage","onemessagesecret","supportteam"];')
s = s.replace("One-Message-Umzug-", "OneMessageSecret-Umzug-").replace("One-Message-Sicherung-", "OneMessageSecret-Sicherung-")
n = s.count("One Message"); s = s.replace("One Message", NAME); assert n > 90, n
# 4. Version 1.0 / Build 1
n = s.count('id="version" data-build="85">Version 1.25</p>'); assert n >= 1, n
VER = os.environ.get("OMS_VERSION", "1.0"); BUILD = int(os.environ.get("OMS_BUILD", "1")); assert re.fullmatch(r"1\.\d+(\.\d+)?", VER)
s = s.replace('id="version" data-build="85">Version 1.25</p>', f'id="version" data-build="{BUILD}">Version {VER}</p>')
s = s.replace(f"{NAME} · Version 1.25<br>", f"{NAME} · Version {VER}<br>")
s = s.replace("Version 1.25 · Nur ihr zwei lest mit", f"Version {VER} · Nur ihr zwei lest mit").replace("Version 1.25 · Only you two can read along", f"Version {VER} · Only you two can read along")
s = s.replace(">Version 1.25<", f">Version {VER}<")
for bad in (">Version 1.25<", "· Version 1.25", "Version 1.25 ·", 'data-build="85"'): assert bad not in s, bad
once('const AUDIT={internal:"15.12.2026",external:null};', 'const AUDIT={internal:"22.12.2026",external:null};')
# 5. Kundendienst: auf dem neuen Server gibt es ihn noch nicht -> ausgeblendet, bis eine ID eingetragen ist
# Kundendienst: Liste von IDs (Umgebungsvariable OMS_SUPPORT="ID1,ID2"), Fingerabdrücke als JSON in OMS_SUPPORT_FP.
# Der erste ist der Kundendienst-Knopf; alle gelten als offizieller Kundendienst.
SUP = [x for x in os.environ.get("OMS_SUPPORT", "").split(",") if x]
for x in SUP: assert re.fullmatch(r"[A-Z2-9]{8}", x), x
SUPFP = json.loads(os.environ.get("OMS_SUPPORT_FP", "{}"))
for k, v in SUPFP.items(): assert k in SUP and re.fullmatch(r"[A-Za-z0-9_-]{16}", v), (k, v)
once('const SUPPORT_ID="QZNXPUX7",SUPPORT_FP="JXFHgwMfkMw4oysG";',
     "const SUPPORT_IDS=" + json.dumps(SUP) + ",SUPPORT_FPS=" + json.dumps(SUPFP) + ";\n"
     "const SUPPORT_ID=SUPPORT_IDS[0]||\"\";\nconst isSup=id=>!!id&&SUPPORT_IDS.includes(id);")
n1 = len(re.findall(r"\b([\w.]+)===SUPPORT_ID\b", s)); n2 = len(re.findall(r"\b([\w.]+)!==SUPPORT_ID\b", s))
s = re.sub(r"\b([\w.]+)===SUPPORT_ID\b", r"isSup(\1)", s); s = re.sub(r"\b([\w.]+)!==SUPPORT_ID\b", r"!isSup(\1)", s)
assert n1 >= 10 and n2 >= 6, (n1, n2)
once("!isSup(c.id)||!SUPPORT_FP||isSup(me.id)", "!isSup(c.id)||!SUPPORT_FPS[c.id]||isSup(me.id)")
once("if(fp!==SUPPORT_FP){", "if(fp!==SUPPORT_FPS[c.id]){")
s = s.replace("SUPPORT_FP ist der Fingerabdruck", "SUPPORT_FPS[id] ist der Fingerabdruck").replace("Ist SUPPORT_FP leer", "Fehlt der Eintrag in SUPPORT_FPS")
assert not re.search(r"SUPPORT_FP(?!S)", s), re.findall(r".{30}SUPPORT_FP(?!S).{30}", s)
once('$("support").onclick=async()=>{\n  try{\n', '$("support").onclick=async()=>{\n  try{\n    if(!SUPPORT_ID)throw new Error(_T("Den Kundendienst gibt es bald."));\n')
once('$("secreport").onclick=()=>openSupport(_T("Sicherheitslücke: "));',
     '$("secreport").onclick=()=>openSupport(_T("Sicherheitslücke: "));\nif(!SUPPORT_ID){$("support").hidden=true;$("secreport").hidden=true}')
# 6. Alte Wege ohne Gerätebindung entfernt (der Server hat sie nicht mehr)
once("""  let dev=true;
  try{await api("pin_setup2",{...auth(),p_verifier:v,p_secret:s,p_device:me.pdev})}
  catch(e){if(!notThere(e))throw e;dev=false;await api("pin_setup",{...auth(),p_verifier:v,p_secret:s})}
  const q={mode,v:2,salt:b64(salt),saltV:b64(saltV),iv:b64(iv),...(dev?{dev:true}:{})};""",
     """  await api("pin_setup2",{...auth(),p_verifier:v,p_secret:s,p_device:me.pdev});
  const q={mode,v:2,salt:b64(salt),saltV:b64(saltV),iv:b64(iv),dev:true};""")
once("""    const s=await (q.dev&&me.pdev?api("pin_unlock2",{p_id:box,p_device:me.pdev,p_verifier:v}):api("pin_unlock",{p_id:box,p_verifier:v})).catch(""",
     """    if(!q.dev||!me.pdev)throw new Error(_T("Bitte mit dem Passwort entsperren und die PIN neu einrichten."));
    const s=await api("pin_unlock2",{p_id:box,p_device:me.pdev,p_verifier:v}).catch(""")
once("""let r=null;try{r=await api("olm_claim2",{p_peer:peer.sid})}catch(e){if(!notThere(e))throw e}
  if(!r)r=await api("olm_claim",{...auth(),p_peer:peer.sid});""",
     """const r=await api("olm_claim2",{p_peer:peer.sid});""")
for old in ('api("pin_setup",', 'api("pin_unlock",', 'api("olm_claim",'): assert old not in s, old
# 7. sw.js-Wächter: nur die neue sw.js ist erlaubt
swh = hashlib.sha256(open(swp, "rb").read()).hexdigest()
m = re.search(r'const SW_OK=\[[^\]]*\];', s); assert m
s = s[:m.start()] + f'const SW_OK=["{swh}"];' + s[m.end():]
once("// 258602c7… = sw.js mit Fix „nie ungeprüft anzeigen“ (15.12.2026), a9c9f4b5… = sw.js mit Schutz der Nebenseiten (16.12.2026)",
     f"// {swh[:8]}… = sw.js Version 1 (onemessagesecret, 22.12.2026): Nebenseiten ohne Skripte, Unterschrift bei jedem Start geprüft")
# 8. Englische Texte für neue Meldungen
import json
m = re.search(r'"Falsche PIN\.":"[^"]*",', s); assert m
s = s[:m.end()] + json.dumps("Den Kundendienst gibt es bald.", ensure_ascii=False) + ":" + json.dumps("Customer support is coming soon.") + "," \
    + json.dumps("Bitte mit dem Passwort entsperren und die PIN neu einrichten.", ensure_ascii=False) + ":" + json.dumps("Please unlock with your password and set up the PIN again.") + "," + s[m.end():]
# 9. CSP ohne 'unsafe-inline' für Skripte: jede Skript-Stelle bekommt ihre Prüfsumme
blocks = re.findall(r"<script>(.*?)</script>", s, re.S)
assert len(blocks) == 6, len(blocks)
hashes = " ".join("'sha256-" + base64.b64encode(hashlib.sha256(b.encode()).digest()).decode() + "'" for b in blocks)
once("script-src 'unsafe-inline' 'wasm-unsafe-eval';", f"script-src {hashes} 'wasm-unsafe-eval';")
assert not re.search(r"<[a-z][^>]*\son[a-z]+=", s), "Inline-Ereignis"
os.makedirs(out, exist_ok=True)
open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(s)
print("index.html", hashlib.sha256(s.encode()).hexdigest(), "sw.js", swh)
