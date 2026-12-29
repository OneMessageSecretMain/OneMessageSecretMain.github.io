#!/usr/bin/env python3
"""Version 1.9 auf Basis der 1.8-Ausgabe: Ablenk-Passwort mit zweitem Bereich, Rechner-Tarnung entfernt (alte Rechnung öffnet weiter),
ungelesene Chats deutlicher, App-Symbol D1, Verschlüsselungs-Bibliotheken aktualisiert. sw.js unverändert.
Aufruf: build_app19.py <index.html aus build_app18> <ausgabe/index.html>"""
import base64, hashlib, json, os, re, sys
src, out = sys.argv[1:3]
D = os.path.dirname(os.path.abspath(__file__))
s = open(src, encoding="utf-8").read()
lies = lambda n: open(os.path.join(D, n), encoding="utf-8").read()
J = lambda x: json.dumps(x, ensure_ascii=False)
def once(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:120]); s = s.replace(old, new)
I = lambda n: f'<svg class="ic" aria-hidden="true"><use href="#i-{n}"/></svg>'
eng = json.loads(lies("englisch19.json"))

# 1. Speicher: zwei Bereiche in einem Eintrag. Außen liegt immer der Hauptbereich, der zweite steckt verschlossen in "zw".
once('const load=()=>JSON.parse(localStorage.getItem(STORE)||"null");', '''const load=()=>JSON.parse(localStorage.getItem(STORE)||"null");
// Version 1.9: raum 0 = Hauptbereich, 1 = zweiter Bereich (Ablenk-Passwort). haupt = der verschlossene Hauptbereich, solange der zweite offen ist.
let raum=0,haupt=null,zwNeu=false;
const NATIV19=!!(window.OMSNative||window.OMSA),PLAIN2=new Set(["n","salt","iv","locked","kdf","pz"]);
// Im Browser können zwei Fenster offen sein: Der Teil, der hier nicht offen ist, kommt deshalb immer frisch aus dem Speicher.
function ganz19(o){
  if(!raum){if(NATIV19||zwNeu||!o.zw)return o;const c=load();return c&&c.zw&&c.zw.n===o.zw.n?{...o,zw:c.zw}:o}
  const c=NATIV19?haupt:load();if(!c)return null;return {...c,...(haupt.zm?{zm:haupt.zm}:{}),zw:o};
}
// Auf volle 64 KB aufgefüllt, damit die Größe nichts verrät.
const voll19=t=>t+" ".repeat((65536-new TextEncoder().encode(t).length%65536)%65536);
function paket19(p){const g=JSON.parse(p.store),r=raum?{...g.zw,id:me.id}:g;for(const k of raum?["n","pz"]:["zw","zm"])delete r[k];p.store=JSON.stringify(r);return p}
function dbNeu19(d){const x=d.createObjectStore("msgs",{keyPath:"mid"});x.createIndex("chat","chat");d.createObjectStore("out",{keyPath:"iv"})}
const dbWeg19=()=>{for(const n of ["onemessage","onemessage-2"])try{indexedDB.deleteDatabase(n)}catch{}};''')
once('"lockAfter","autolock","pinShuffle"]);', '"lockAfter","autolock","pinShuffle","zw","zm"]);')
once('function writeStore(obj){if(dicht)return;try{', 'function writeStore(obj){if(dicht)return;obj=ganz19(obj);if(!obj)return;try{')
once('if(k!=="vault")(PLAIN.has(k)?outer:inner)[k]=v;', 'if(k!=="vault")((raum?PLAIN2:PLAIN).has(k)?outer:inner)[k]=v;')
once('encrypt(new TextEncoder().encode(JSON.stringify(inner)));', 'encrypt(new TextEncoder().encode(raum?voll19(JSON.stringify(inner)):JSON.stringify(inner)));')
once('const r=indexedDB.open("onemessage",1);', 'const r=indexedDB.open(raum?"onemessage-2":"onemessage",1);')
once('r.onupgradeneeded=()=>{const s=r.result.createObjectStore("msgs",{keyPath:"mid"});s.createIndex("chat","chat");r.result.createObjectStore("out",{keyPath:"iv"})};', 'r.onupgradeneeded=()=>dbNeu19(r.result);')
a = s.index('const $=id=>document.getElementById(id);'); assert s[a:].count('indexedDB.deleteDatabase("onemessage")') == 4
s = s[:a] + s[a:].replace('indexedDB.deleteDatabase("onemessage")', 'dbWeg19()')
once('const pack=JSON.stringify({v:1,id:me.id,at:Date.now(),store:localStorage.getItem(STORE),msgs:mvOut(rows),out:mvOut(out)});', 'const pack=JSON.stringify(paket19({v:1,id:me.id,at:Date.now(),store:localStorage.getItem(STORE),msgs:mvOut(rows),out:mvOut(out)}));')

# 2. Rechner-Tarnung weg
once('<option value="calc">Tarnmodus (Rechner)</option>', '')
once('<div id="calc" hidden><div id="cdisp"><small id="cexpr"></small><span id="cres">0</span></div><div id="ckeys"></div></div>\n', '')
a = s.index('// Ein echter Taschenrechner. Die geheime Rechnung mit "=" öffnet die App.'); b = s.index('// Einstellen in Sicherheit\n', a); s = s[:a] + s[b:]
a = s.index('function lockView(mode){'); b = s.index('\n}\n', a) + 3
s = s[:a] + '''function lockView(mode){
  const m0=mode||(me&&me.zm)||(me.q&&me.q.mode)||"pw",m=m0==="calc"?"pw":m0;
  $("unlock").hidden=m!=="pw";$("pinpad").hidden=m!=="pin";document.title=_T("One Message Secret");
  $("pin").placeholder=me&&me.q&&me.q.mode==="calc"?_T("Passwort oder bisherige Rechnung"):_T("Passwort");
  $("biobtn").hidden=!me||!me.bio;$("biolab").textContent=IOS?_T("Face ID oder Touch ID"):_T("Fingerabdruck oder Gesicht");
  if(m==="pin")pinKeys();
}
''' + s[b:]
once('    if(me.q&&me.q.mode==="calc")return fail(new Error(_T("Mit dem Rechner geht das nicht zusammen, sonst wäre die Tarnung zu sehen.")));\n', '')
once('$("q1").placeholder=m==="pin"?_T("Neue PIN (6 bis 16 Ziffern)"):_T("Geheime Rechnung, z. B. 4711×38");', '$("q1").placeholder=_T("Neue PIN (6 bis 16 Ziffern)");')
once('$("q1").inputMode=$("qw2").inputMode=m==="pin"?"numeric":"text";', '$("q1").inputMode=$("qw2").inputMode="numeric";')
a = s.index('$("qhelp").textContent=m==="pin"?_T('); b = s.index(':_T("Die App sieht dann aus wie ein Taschenrechner.', a); c = s.index('");', b) + 3
s = s[:a] + s[a:b].replace('m==="pin"?', '', 1) + ';' + s[c:]
once('''    const norm=s=>s.replace(/\\s/g,"").replace(/[*xX]/g,"×").replace(/[\\/:]/g,"÷").replace(/-/g,"−").replace(/,/g,".");
    const c1=m==="pin"?$("q1").value.trim():norm($("q1").value),c2=m==="pin"?$("qw2").value.trim():norm($("qw2").value);''', '    const c1=$("q1").value.trim(),c2=$("qw2").value.trim();')
a = s.index('    if(m==="calc"&&(!/^[0-9.+−×÷]{6,30}$/.test(c1)'); b = s.index('\n', a) + 1; s = s[:a] + s[b:]
a = s.index('$("qdone").textContent=m==="pin"?_T("PIN gespeichert. Beim nächsten Sperren kommt das Ziffernfeld."):'); b = s.index('_T("Rechner gespeichert."));', a) + len('_T("Rechner gespeichert."));')
s = s[:a] + '$("qdone").textContent=_T("PIN gespeichert. Beim nächsten Sperren kommt das Ziffernfeld.");done(_T("PIN gespeichert."));' + s[b:]
once(':q==="calc"?_T("Tarnmodus")', '')
once('INTRO=["seam","id","burn","calc","honest"],DISC=["seam","meet","burn","once","calc","panic","voice"]', 'INTRO=["seam","id","burn","honest"],DISC=["seam","meet","burn","once","panic","voice"]')
once('zeile14("lock",_T("Tarnung als Taschenrechner"),_T("Eine geheime Rechnung öffnet die App")),', '')

# 3. Zeile „Ablenk-Passwort“ im Notfallschutz
once('<details class="fold" id="panicbox">', f'<button type="button" class="row nav" id="zw19"><i class="ai">{I("eyeoff")}</i><span>Ablenk-Passwort<small>Öffnet einen zweiten Bereich statt deiner Chats</small></span><em id="zw19s">Aus</em>{I("next")}</button><details class="fold" id="panicbox">')

# 4. Texte und Wörterliste
EN = "const EN=new Map("
def text(old, neu, en):
    global s
    m = re.search(re.escape(J(old)) + r':"(?:[^"\\]|\\.)*"', s); assert m, old[:60]
    s = s[:m.start()] + J(neu) + ":" + J(en) + s[m.end():]
    s = s.replace(J(old), J(neu)).replace(">" + old + "<", ">" + neu + "<"); assert s.count(old) == 0, (s.count(old), old[:60])
text("Passwort, PIN oder getarnt als Rechner.", "Passwort oder PIN.", eng["Passwort oder PIN."])
text("Gilt auch mit PIN oder Rechner weiter.", "Gilt auch mit PIN weiter.", eng["Gilt auch mit PIN weiter."])
m = re.search(r'"(Beim Rechner tippst du deine geheime Rechnung[^"]*)":"', s); assert m
neu = "Die PIN ist bequemer, aber schwächer als das Passwort, wenn jemand das Gerät stiehlt."; text(m.group(1), neu, eng[neu])
text("Braucht Internet. Dein Standort wird nicht mitgeschickt. Bei Lebensgefahr ruf die 110 oder 112. Deine Kontakte brauchen mindestens Version 1.6. Im getarnten Taschenrechner geht der Code nicht.", "Braucht Internet. Dein Standort wird nicht mitgeschickt. Bei Lebensgefahr ruf die 110 oder 112. Deine Kontakte brauchen mindestens Version 1.6.", "Needs internet. Your location is not sent. If a life is in danger, call 112 or your local emergency number. Your contacts need at least version 1.6.")
text("Rechnungen im getarnten Taschenrechner zählen nicht. Deine ID bleibt auf dem Server. Mit einer ID-Sicherung kannst du sie weiter nutzen, die Chats sind gelöscht.", "Deine ID bleibt auf dem Server. Mit einer ID-Sicherung kannst du sie weiter nutzen, die Chats sind gelöscht. ", "Your ID stays on the server. With an ID backup you can keep using it, the chats are deleted. ")
text("Rechnungen im getarnten Taschenrechner zählen nicht. Deine ID bleibt auf dem Server. Mit einer ID-Sicherung kannst du damit weitermachen, die Chats sind weg.", "Deine ID bleibt auf dem Server. Mit einer ID-Sicherung kannst du damit weitermachen, die Chats sind weg.", "Your ID stays on the server. With an ID backup you can carry on with it, the chats are gone.")
once("pin code taschenrechner tarnung passwort", "pin code passwort")
s = s.replace("beide Version 1.8", "beide Version 1.9").replace("both need version 1.8", "both need version 1.9").replace("both have version 1.8", "both have version 1.9")
i = s.index('  calc:{t:_T("Sieht aus wie ein Taschenrechner")'); s = s[:i] + s[s.index("\n", i) + 1:]   # alter Einführungstext
i = s.index("  calc(sc){\n"); s = s[:i] + s[s.index("\n  },\n", i) + 6:]   # und seine Szene
e0 = s.index(EN); e1 = s.index("\n", e0); paare = re.findall(r'("(?:[^"\\]|\\.)*"):("(?:[^"\\]|\\.)*")(?=[,}])', s[e0:e1])
liste = {json.loads(x): json.loads(y) for x, y in paare}
rest = s[e0:e1][max(x.end() for x in re.finditer(r'"(?:[^"\\]|\\.)*":"(?:[^"\\]|\\.)*"', s[e0:e1])):]
kopf = re.match(r'const EN=new Map\(LANG==="en"\?Object\.entries\(\{', s[e0:e1]).group(0)
js = lies("app19.js")
ohne = s[:e0] + s[e1:] + js
for t in [t for t in liste if re.search("[Rr]echner|Tarnmodus|geheime Rechnung|Deine Rechnung|Die Rechnung braucht|Tarnung einrichten", t)]:
    if t not in eng and J(t) not in ohne and ">" + t + "<" not in ohne: del liste[t]
for k, v in eng.items(): liste.setdefault(k, v) if k in ("Neu", "Heute", "Gestern", "Passwort ändern", "Einrichten") else liste.update({k: v})
s = s[:e0] + kopf + ",".join(J(a) + ":" + J(b) for a, b in liste.items()) + rest + s[e1:]

# 5. Aussehen
B = ":is(#_a#_b#_c#_d#_e#_f#_g#_h#_i#_j#_k#_l#_m#_n,html)"
regeln = [B + " " + sel.strip() + "{" + ";".join(d.strip() + "!important" for d in body.split(";") if d.strip()) + "}" if "," not in sel else ",".join(B + " " + x.strip() for x in sel.split(",")) + "{" + ";".join(d.strip() + "!important" for d in body.split(";") if d.strip()) + "}"
          for sel, body in re.findall(r"([^{}]*)\{([^{}]*)\}", lies("app19.css"))]
i = s.rindex("</style>", 0, s.index("<body")); s = s[:i] + "/* ---------- Version 1.9 ---------- */\n" + "\n".join(regeln) + "\n" + s[i:]

# 6. Symbol D1 (Schlüssel mit grüner Nachricht als Griff)
for rel, datei in (("apple-touch-icon", "symbol-180.png"), ("icon", "symbol-96.png")):
    d = base64.b64encode(open(os.path.join(D, datei), "rb").read()).decode()
    s, n = re.subn(rf'(<link rel="{rel}" href=")data:image/png;base64,[A-Za-z0-9+/=]+(")', lambda m: m.group(1) + "data:image/png;base64," + d + m.group(2), s); assert n == 1, (rel, n)

# 7. Verschlüsselungs-Bibliotheken: gleicher Umfang, neuere Fassungen (siehe omc19.sh)
a = s.index("<script>/* @noble/post-quantum 0.8, "); b = s.index("</script>", a); s = s[:a] + "<script>" + lies("omc19.js") + s[b:]

# 8. Code, Version, Prüfsummen
i = s.rindex("</script>"); s = s[:i] + js + s[i:]   # ganz am Ende, damit die Änderungen nach allen anderen Teilen gelten
s, n = re.subn(r"Version 1\.8(?!:| -{5}|\.|[,)])", "Version 1.9", s); print("Version", n)
once('id="version" data-build="14"', 'id="version" data-build="15"')
fehlt = sorted({t for t in re.findall(r'_T\("((?:[^"\\]|\\.)*)"\)', s) if json.loads('"' + t + '"') not in liste} - {"Build ", "Deutsch", "English", "Lena", "One Message Secret", "Pause", "🎬 Video"})
if fehlt: raise SystemExit("ohne Englisch: " + "\n".join(fehlt))
body = s[s.index("<body"):s.index("<script>", s.index("<body"))]
ids = re.findall(r'\sid="([^"]+)"', body); assert len(ids) == len(set(ids)), "doppelte Kennung"
for n in set(re.findall(r'(?:icon|zeile14|schalt17|kopf19)\("([a-z0-9]+)"', js)): assert f'id="i-{n}"' in s, "Zeichen fehlt: " + n
blocks = re.findall(r"<script>(.*?)</script>", s, re.S); assert len(blocks) == 6
h = " ".join("'sha256-" + base64.b64encode(hashlib.sha256(b.encode()).digest()).decode() + "'" for b in blocks)
s, n = re.subn(r"script-src (?:'sha256-[A-Za-z0-9+/=]+' ?)+'wasm-unsafe-eval';", f"script-src {h} 'wasm-unsafe-eval';", s); assert n == 1
open(out, "w", encoding="utf-8").write(s)
print("index.html", hashlib.sha256(s.encode()).hexdigest(), len(s))
