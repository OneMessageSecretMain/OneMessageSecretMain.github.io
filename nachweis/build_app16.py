#!/usr/bin/env python3
"""Version 1.6 auf Basis der 1.5.1-Ausgabe: Notfall-Kontakte, Stiller Hilferuf, Warnung bei neuem Gerät, Anzeige bei einem anderen
Schlüssel, Löschen nach falschen Passwörtern, Nachrichten verdecken, Rundgang, Darstellung als ruhige Zeilen, bessere Lesbarkeit.
Braucht Server 1.3 (server_1_3.sql und gateway.ts). sw.js bleibt unverändert.
Aufruf: build_app16.py <index.html aus build_app151> <ausgabe/index.html>"""
import base64, hashlib, json, os, re, sys
src, out = sys.argv[1:3]
D = os.path.dirname(os.path.abspath(__file__))
s = open(src, encoding="utf-8").read()
lies = lambda n: open(os.path.join(D, n), encoding="utf-8").read()
def once(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:110]); s = s.replace(old, new)
I = lambda n: f'<svg class="ic" aria-hidden="true"><use href="#i-{n}"/></svg>'
J = lambda x: json.dumps(x, ensure_ascii=False)

# 1. Neue Zeilen, klarere Namen
once('<label class="row"><span>„Schreibt gerade“', '<label class="row"><span>Nachrichten verdecken<small>Texte sind unscharf, bis du sie gedrückt hältst.</small></span><input type="checkbox" role="switch" data-set="hideMsgs"></label>\n<label class="row"><span>„Schreibt gerade“')
once('typing:["pen","t-blue"],', 'typing:["pen","t-blue"],hideMsgs:["eyeoff","t-violet"],'); once('cover:["eyeoff","t-violet"]', 'cover:["grid","t-violet"]')
once('<span>Inhalt verdecken<button', '<span>In der App-Übersicht verstecken<button'); once('<small>Inhalt in der App-Übersicht verstecken.</small>', '<small>Legt eine Abdeckung über die App, sobald du wechselst.</small>')
once('<button type="button" class="row nav rot13" id="panicnow">', f'<button type="button" class="row nav" id="nk16"><i class="ai">{I("users")}</i><span>Notfall-Kontakte<small id="nk16s">Aus</small></span>{I("next")}</button><button type="button" class="row nav" id="hr16"><i class="ai">{I("bell")}</i><span>Stiller Hilferuf<small id="hr16s">Aus</small></span>{I("next")}</button><button type="button" class="row nav" id="fp16"><i class="ai">{I("lock")}</i><span>Falsche Passwörter<small id="fp16s">Aus</small></span>{I("next")}</button><label class="row" id="ng16"><i class="ai">{I("phone")}</i><span>Warnung bei neuem Gerät<small>Wenn jemand deine ID mit einer Sicherung auf ein anderes Handy holt.</small></span><input type="checkbox" role="switch" data-set="newDevWarn"></label><button type="button" class="row nav rot13" id="panicnow">')
once('const DEFAULTS={', 'const DEFAULTS={hideMsgs:false,newDevWarn:false,')
once('cover:"app übersicht verstecken",', 'cover:"app übersicht verstecken inhalt verdecken",hideMsgs:"unscharf blur verstecken mitlesen",newDevWarn:"anmeldung fremdes gerät sicherung",')
ALT = "Sieht deine IP-Adresse, aber nur verschlüsselte Daten, und speichert nichts. Ihn betreibt derzeit derselbe Betreiber wie den Server: Das schützt gegen Angreifer und Datenlecks, nicht gegen den Betreiber selbst."
T = json.loads(lies("englisch16.json"))
NEU = next(k for k in T if k.startswith("Sieht deine IP-Adresse, die Uhrzeit"))
once("</b>" + ALT + "</span>", "</b>" + NEU + "</span>")

# 2. Sperre: echte falsche Eingaben zählen, auf Wunsch leert sich die App
once('"fails","blockedUntil","calcFails","theme"', '"fails","blockedUntil","calcFails","fpn","wipeAt","nkp","hrx","theme"')
once('"fails","blockedUntil","calcFails","push"', '"fails","blockedUntil","calcFails","fpn","ngAt","ngOk","ngAn","kal","push"')  # der Zähler gehört nicht in die ID-Sicherung
once('me.fails=0;me.blockedUntil=0;me.calcFails=0;', 'me.fails=0;me.blockedUntil=0;me.calcFails=0;me.fpn=0;')
once('    if(await panicHit($("pin").value))return panicWipe();\n    me.fails=(me.fails||0)+1;', '    if(await panicHit($("pin").value))return panicWipe();\n    // Stiller Hilferuf: sieht genauso aus wie ein falsches Passwort, zählt aber nicht.\n    const hr=await hrTry($("pin").value);\n    if(!hr&&err&&err.message===_T("Falsches Passwort.")&&zuViel16())return panicWipe();\n    if(!hr)me.fails=(me.fails||0)+1;')
once('    if(me.fails>=5)me.blockedUntil=Date.now()+Math.min(3600,30*2**(me.fails-5))*1000;\n    save();fail(err);$("pin").value="";', '    if(!hr&&me.fails>=5)me.blockedUntil=Date.now()+Math.min(3600,30*2**(me.fails-5))*1000;\n    save();fail(err);$("pin").value="";')
once('  if(wait>0&&await panicHit($("pin").value))return panicWipe();', '  if(wait>0&&await panicHit($("pin").value))return panicWipe();\n  if(wait>0)await hrTry($("pin").value);')
once('catch(err){if(!/Internet/.test(err.message))countFail();', 'catch(err){const hr=await hrTry(code);if(!hr&&err&&err.message===_T("Falsche PIN.")&&zuViel16())return panicWipe();if(!hr&&!/Internet/.test(err.message))countFail();')
once('if(w>0&&pinBuf&&await panicHit(pinBuf))return panicWipe();', 'if(w>0&&pinBuf&&await panicHit(pinBuf))return panicWipe();if(w>0&&pinBuf)await hrTry(pinBuf);')
# Andere Codes dürfen nicht gleich dem Hilfe-Code sein
once('if(code===pw)throw new Error(_T("Der Notfall-Code muss anders sein als dein Passwort."));', 'if(code===pw)throw new Error(_T("Der Notfall-Code muss anders sein als dein Passwort."));if(await hrHit(code))throw new Error(_T("Der Notfall-Code muss anders sein als dein Hilfe-Code."));')
once('if($("pw1").value!==$("pw2").value)throw new Error(_T("Die neuen Passwörter sind nicht gleich."));\n    if(!await confirmBox', 'if($("pw1").value!==$("pw2").value)throw new Error(_T("Die neuen Passwörter sind nicht gleich."));\n    if(await hrHit($("pw1").value))throw new Error(_T("Das ist dein Hilfe-Code. Nimm ein anderes Passwort."));\n    if(!await confirmBox')
once('async function makeQuick(mode,code,secret){\n', 'async function makeQuick(mode,code,secret){\n  if(await hrHit(code))throw new Error(_T("Das ist dein Hilfe-Code. Nimm eine andere PIN."));\n')
once('<p><b>Speicherdauer:</b> Deine ID bleibt,', '<p><b>Notfall-Kontakte:</b> Richtest du welche ein, weiß der Server, dass und wie viele du hast, aber nicht, wer sie sind. Löscht dich einer, bleibt ein zufälliger Vermerk ohne deine ID übrig, damit sich die App auf deinem Gerät leeren kann.</p>\n<p><b>Speicherdauer:</b> Deine ID bleibt,')
# Sperren und Leeren: Danach darf bis zum Neustart der Seite nichts mehr geschrieben werden. Bis 1.5 konnte ein Speichern genau in diesem
# Moment den offenen Inhalt unverschlüsselt ablegen. Beim Notfall-Löschen ist der Speicher jetzt außerdem als Erstes weg, nicht als Letztes.
once('let VK=null,saveT=0;', 'let VK=null,saveT=0,dicht=false;')
once('function writeStore(obj){try{', 'function writeStore(obj){if(dicht)return;try{')
once('flushSave();VK=null;mySid=null;', 'flushSave();dicht=true;VK=null;mySid=null;')
once('VK=null;clearTimeout(saveT);localStorage.removeItem(STORE);location.replace(location.pathname);', 'location.replace(location.pathname);')
once('async function panicWipe(){\n', 'async function panicWipe(){\n  dicht=true;VK=null;clearTimeout(saveT);localStorage.removeItem(STORE);\n')
once("""  try{(await idb()).close()}catch{}
  try{indexedDB.deleteDatabase("onemessage")}catch{}
  try{sessionStorage.clear()}catch{}""", """  try{(await Promise.race([idb(),sleep(1500).then(()=>{throw 0})])).close()}catch{}
  try{indexedDB.deleteDatabase("onemessage")}catch{}
  try{sessionStorage.clear()}catch{}""")
assert s.count('VK=null;clearTimeout(saveT);localStorage.removeItem(STORE);location.reload();') == 3
s = s.replace('VK=null;clearTimeout(saveT);localStorage.removeItem(STORE);location.reload();', 'dicht=true;VK=null;clearTimeout(saveT);localStorage.removeItem(STORE);location.reload();')
# Server: neue Funktionen, neue Nachrichtenarten
once('pin_unlock2:"pin",inbox_put2:"put"', 'pin_unlock2:"pin",nk_fire:"pin",inbox_put2:"put"')
once('vck=null,tck=null,jrq=null;\n', 'vck=null,tck=null,jrq=null,nk=null;\n')
once('else if(x.e===TYPE)typing=true;', 'else if(x.e===TYPE)typing=true;\n      else if(x.e===NK16&&MIDRE.test(x.id)&&/^[qacxhji]$/.test(x.k))nk=x;')
once('if(!react&&!edit&&!part&&!typing&&!vote)return null;', 'if(!react&&!edit&&!part&&!typing&&!vote&&!nk)return null;')
once('del,vok,vck,tck,jrq};', 'del,vok,vck,tck,jrq,nk};')
once('  if(r.vok)return vokIn(f,r.vok);\n', '  if(r.nk)return nkIn(f,r.nk);\n  if(r.vok)return vokIn(f,r.vok);\n')
once('    const ok=o&&typeof o.f==="string"', '    if(o&&o.t===9){curPq=!!o.pq;changed=await hrIn(o).catch(()=>false)||changed;acks.push(row.id);continue}\n    const ok=o&&typeof o.f==="string"')
once('un64(me.contacts[peer.id]),EC,false,[]);\n  const key=await envKey(', 'un64(peer.pub||me.contacts[peer.id]),EC,false,[]);\n  const key=await envKey(')
once('un64(me.contacts[peer.id]),EC,false,[]);\n  const bits=', 'un64(peer.pub||me.contacts[peer.id]),EC,false,[]);\n  const bits=')
once('const pq=await pqOf(peer).catch(()=>null);if(pq)return sealEnv2(peer,obj,pq);', 'const pq=peer.ohnepq?null:await pqOf(peer).catch(()=>null);if(pq)return sealEnv2(peer,obj,pq);')
once('if(await weg()){await sleep(4000);if(await weg())$("gone").hidden=false}', 'if(await nkWach())return;if(await weg()){await sleep(4000);if(await weg())$("gone").hidden=false}else await ngPruef()')
# Anderer Schlüssel: sperrt und zeigt es deutlich. Beim monatlichen Nachsehen wird auch der Ausweis-Schlüssel verglichen
once('if(r.ik!==k.ik||r.sk!==k.sk)throw new Error(', 'if(r.ik!==k.ik||r.sk!==k.sk){kalSetz(peer.id);throw new Error('); once('_T(" hat sich geändert. Aus Sicherheitsgründen wird nichts gesendet."));', '_T(" hat sich geändert. Aus Sicherheitsgründen wird nichts gesendet."))}')
once('try{r=await api("pq_get",{p_id:peer.sid})}', 'try{r=await api("pq_get",{p_id:peer.sid});await kalSchau(peer.id,peer.sid)}')
once('const both=(c,id)=>checked(c,id)', 'const both=(c,id)=>!kal16(id)&&checked(c,id)'); once('const bothT=(c,id)=>', 'const bothT=(c,id)=>!kal16(id)&&')
once('<b>Grob die Größe</b>', '<b>Notfall-Kontakte</b>Dass du welche hast und wie viele, aber nicht, wer sie sind.</span></div><div class="li"><i class="ai amber">'+I("eye")+'</i><span><b>Grob die Größe</b>')
once('h.textContent=t;h.hidden=false;', 'h.textContent=t+rest16();h.hidden=false;'); once('q.textContent=t;q.hidden=false;', 'q.textContent=t+rest16();q.hidden=false;')

# 3. Verdecken: Gedrückthalten zeigt dann den Text statt des Menüs. Fenster von unten: klare Vorschau nur bei der Darstellung
once('t=0;if(selected||!el.isConnected)return;clearTimeout(tapT);', 't=0;if(selected||!el.isConnected||setting("hideMsgs"))return;clearTimeout(tapT);')
once('document.querySelector("#fen14 .fbox").replaceChildren(k,...inhalt);$("fen14").hidden=false;', 'document.querySelector("#fen14 .fbox").replaceChildren(k,...inhalt);$("fen14").classList.remove("klar16");$("fen14").hidden=false;')
once('...pv15(li))}', '...pv15(li));t.classList.add("prev16")}')

# 4. Aussehen
V = ":is(#_a#_b#_c#_d#_e#_f#_g#_h#_i#_j#_k#_l,html)"
regeln = [",".join(V + " " + x.strip() for x in sel.replace("(small,.rx,.vp)", "(small):not(.rx):not(.vp)").split(",")) + "{" + ";".join(d.strip() + "!important" for d in body.split(";") if d.strip()) + "}"
          for sel, body in re.findall(r"([^{}]*)\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", lies("app16.css"), flags=re.S))]
# Eigene Nachrichten: weiße Schrift hat überall mindestens 4,5 zu 1. Bis 1.5.1 war sie im hellen Design auf Blau, Lila und Orange kaum lesbar.
for wo, farbe in {"[data-theme=light][data-accent=green]": "#17803a,#116a2e", "[data-theme=light][data-accent=blue]": "#2f6fe6,#2559cc", "[data-theme=light][data-accent=violet]": "#7c4fe6,#6539cf",
                  "[data-accent=orange]": "#c2570c,#a94708", ":not([data-theme=light])[data-accent=blue]": "#2f6fe6,#2559cc"}.items():
    regeln.append(f"{V}{wo}{{--mine:linear-gradient(135deg,{farbe})!important}}")
regeln += [f"{V}[data-theme=light] .msg:not(.me)>small{{color:#5f5f66!important}}", f"{V}[data-theme=light] :is(.stat.good,.z14>em.good){{color:#157a37!important}}",
           f'{V}[style*="130%"] .segs button{{font-size:.84rem!important;padding-left:9px!important;padding-right:9px!important}}', f'{V}[style*="130%"] .solo15{{font-size:.93em!important}}']
regeln += [f"{V}{{--warn16:#ff9f0a}}", f"{V}[data-theme=light]{{--warn16:#9a5400}}"]
i = s.rindex("</style>", 0, s.index("<body")); s = s[:i] + "/* ---------- Version 1.6 ---------- */\n" + "\n".join(regeln) + "\n" + s[i:]
once("// Startbild ausblenden, sobald die App steht\n", lies("app16.js") + "// Startbild ausblenden, sobald die App steht\n")

# 5. Wörterliste, Version, Prüfsummen
en = s[s.index("const EN=new Map("):]; en = en[:en.index("\n")]; neu = en
for t in (ALT, "Inhalt verdecken", "Inhalt in der App-Übersicht verstecken."):
    neu, k = re.subn(re.escape(J(t)) + r':"(?:[^"\\]|\\.)*",', "", neu); assert k >= 1, t
m = re.search(r'"Falsche PIN\.":"[^"]*",', neu); assert m
neu = neu[:m.end()] + "".join(J(a) + ":" + J(b) + "," for a, b in T.items() if J(a) + ":" not in neu) + neu[m.end():]
once(en, neu)
s, n = re.subn(r"([Vv]ersion) 1\.5\.1(?!:| -{5})", r"\1 1.6", s); assert n == 8, n
once('id="version" data-build="11"', 'id="version" data-build="12"')
js = lies("app16.js")
fehlt = sorted({t for t in re.findall(r'_T\("((?:[^"\\]|\\.)*)"\)', js) if J(t) + ":" not in neu}); assert not fehlt, fehlt
body = s[s.index("<body"):s.index("<script>", s.index("<body"))]
ids = re.findall(r'\sid="([^"]+)"', body); assert len(ids) == len(set(ids)), "doppelte Kennung"
for n in set(re.findall(r'(?:icon|zeile14|st)\("([a-z0-9]+)"', js)): assert f'id="i-{n}"' in s, "Zeichen fehlt: " + n
blocks = re.findall(r"<script>(.*?)</script>", s, re.S); assert len(blocks) == 6
h = " ".join("'sha256-" + base64.b64encode(hashlib.sha256(b.encode()).digest()).decode() + "'" for b in blocks)
s, n = re.subn(r"script-src (?:'sha256-[A-Za-z0-9+/=]+' ?)+'wasm-unsafe-eval';", f"script-src {h} 'wasm-unsafe-eval';", s); assert n == 1
open(out, "w", encoding="utf-8").write(s)
print("index.html", hashlib.sha256(s.encode()).hexdigest(), len(s))
