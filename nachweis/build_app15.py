#!/usr/bin/env python3
"""Version 1.5 auf Basis der 1.4.1-Ausgabe: Dateien senden, Alles aus dem Chat, Rückgängig, Schriftart wählen,
viele Kleinigkeiten und Sicherheit (Notfall-Code, Umzugs-Datei, Rechner-Tarnung).
Aufruf: build_app15.py <index.html aus build_app141> <ausgabe/index.html>"""
import base64, hashlib, json, os, re, sys
src, out = sys.argv[1:3]
D = os.path.dirname(os.path.abspath(__file__))
s = open(src, encoding="utf-8").read()
lies = lambda n: open(os.path.join(D, n), encoding="utf-8").read()
def once(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:110]); s = s.replace(old, new)

# ---------------------------------------------------------------- 1. Schriftart: Schriften über Variablen
s = re.sub(r"(font-family:|font:[^;{}]*? )Text12,", r"\1var(--tx),", s)
def tit(m):
    b = m.group(0)
    return b if "src:" in b else b.replace("font-family:Titel12,", "font-family:var(--ti),").replace("font-weight:440!important", "font-weight:var(--tg)!important")
s = re.sub(r"\{[^{}]*Titel12,[^{}]*\}", tit, s)
EXT = "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF"
LAT = "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD"
regeln = []
for n, (a, b) in json.loads(lies("schriften15.json")).items():
    for d, u in ((a, LAT), (b, EXT)):
        regeln.append("@font-face{" + ("size-adjust:108%;" if n == "Buch15" else "") + f"font-family:{n};font-weight:200 900;font-display:block;unicode-range:{u};src:url(data:font/woff2;base64,{d}) format('woff2')}}")
regeln.append(":root{--tx:Text12;--ti:Titel12;--tg:440}")
for k, (a, b, g) in {"std": ("Text12", "Titel12", 440), "sys": ("system-ui", "system-ui", 650), "rund": ("Rund15", "Rund15", 750), "buch": ("Buch15", "Titel12", 440), "les": ("Les15", "Les15", 700)}.items():
    regeln.append(f":root[data-face={k}],.f15[data-v={k}]{{--tx:{a};--ti:{b};--tg:{g}}}")

# ---------------------------------------------------------------- 2. Aussehen
def teile(t, z=","):
    r, d, a = [], 0, ""
    for ch in t:
        if ch in "([": d += 1
        if ch in ")]": d -= 1
        if ch == z and not d: r.append(a); a = ""
        else: a += ch
    return r + [a]
V = ":is(#_a#_b#_c#_d#_e#_f#_g#_h#_i#_j,html)"
css = re.sub(r"/\*.*?\*/", "", lies("app15.css"), flags=re.S)
for sel, body in re.findall(r"([^{}]*)\{([^{}]*)\}", css):
    neu = [("html" + V + x[4:] if x.startswith("html") else V + " " + x) for x in map(str.strip, teile(sel.strip()))]
    regeln.append(",".join(neu) + "{" + ";".join(d.strip() + "!important" for d in teile(body, ";") if d.strip()) + "}")
regeln.append("@media (max-width:389px){" + V + " .seg13:not(.breit) button{min-width:35px!important}}")
regeln.append("@keyframes ring15{to{stroke-dashoffset:62.9}}")
i = s.rindex("</style>", 0, s.index("<body")); s = s[:i] + "/* ---------- Version 1.5 ---------- */\n" + "\n".join(regeln) + "\n" + s[i:]

# ---------------------------------------------------------------- 3. Seiten
once('<label class="row"><span>Schriftgröße</span>', '<label class="row"><span>Schriftart</span><select data-sel="face"><option value="std">Standard</option><option value="sys">Schlicht</option><option value="rund">Rund</option><option value="buch">Buch</option><option value="les">Lesbar</option></select></label>\n<label class="row"><span>Schriftgröße</span>')
X = '<svg class="ic" aria-hidden="true"><use href="#i-x"/></svg>'
s = s.replace('aria-label="Schließen">✕</button>', 'aria-label="Schließen">' + X + '</button>'); once('aria-label="Antwort abbrechen">✕</button>', 'aria-label="Antwort abbrechen">' + X + '</button>')
i = s.index('<span>Testen, ob es klappt'); j = s.rindex('#i-bell"', 0, i); assert i - j < 200; s = s[:j] + '#i-send2"' + s[j + 8:]
once('Beim Verbinden sieht der Server technisch bedingt deine IP-Adresse.</p>', 'Deine IP-Adresse sieht nur der Vermittler (Cloudflare), nicht der Server mit den Nachrichten.</p>')
once('Beim Verbinden sieht der Server technisch bedingt deine IP-Adresse.":"', 'Deine IP-Adresse sieht nur der Vermittler (Cloudflare), nicht der Server mit den Nachrichten.":"')
once('When connecting, the server sees your IP address for technical reasons.",', 'Only the relay (Cloudflare) sees your IP address, not the server with the messages.",')
once('placeholder="Neues Passwort (8 bis 36 Zeichen)"', 'placeholder="Neues Passwort (ab 8 Zeichen)"')
once('placeholder="Notfall-Code (mind. 4 Zeichen)" required minlength="4"', 'placeholder="Notfall-Code (ab 6 Zeichen)" required minlength="6"')
once('<button type="button" id="pmonce">', '<button type="button" id="pmdat"><svg class="ic" aria-hidden="true"><use href="#i-doc"/></svg><span>Datei</span></button><button type="button" id="pmonce">')
once('<input id="vfile" type="file" accept="video/*" hidden>', '<input id="vfile" type="file" accept="video/*" hidden><input id="dfile" type="file" hidden>')
once('<div id="mediabox" hidden><h2>Fotos <small id="mediacount"></small></h2><div id="media"></div><button type="button" id="mediaall" class="textbtn" hidden>Alle anzeigen</button></div>', '<div id="mediabox" hidden><h2>Aus dem Chat</h2><div id="media"></div><div id="mediaz15" class="g14"></div></div>')
once('$("mediaall").onclick=', 'if($("mediaall"))$("mediaall").onclick=')
once('<div id="seite14" hidden', '<div id="undo15" hidden role="status"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="10"/></svg><span></span><button type="button">Rückgängig</button></div>\n<div id="seite14" hidden')

# ---------------------------------------------------------------- 4. Kleinigkeiten im Programm
once('"accent","font","bubble","compact"', '"accent","face","font","bubble","compact"')
once('DEFAULTS={', 'DEFAULTS={face:"std",')
once('r.dataset.bubble=setting("bubble");', 'r.dataset.face=setting("face");r.dataset.bubble=setting("bubble");')
once('for(const k of ["theme","accent","font","bubble"])', 'for(const k of ["theme","accent","face","font","bubble"])')
once('else if(k==="font"){b.textContent="A"', 'else if(k==="face"){b.className="f15";g.classList.add("breit","seg15");b.innerHTML="<b>Ag</b><small></small>";b.lastChild.textContent=o.textContent}\n    else if(k==="font"){g.classList.add("breit","gr15");b.textContent="A"')
once('segs.push(zeig);zeig();', 'segs.push(zeig);zeig();if(k==="face"&&!row.querySelector(":scope>.ai")){const z=document.createElement("i");z.className="ai";z.textContent="Aa";z.style.cssText="font:600 .86rem/1 var(--tx),system-ui;font-style:normal";row.prepend(z)}')
once('a.append(neu14("span","",rest));\n}', '{const p=Math.max(6,25-url.host.length);a.append(neu14("span","",rest.length>p+1?rest.slice(0,p)+"…":rest))}\n}')
once('n.enterKeyHint="done";', 'n.enterKeyHint="done";const zl=neu14("small","zl15","0/30"),zz=()=>{zl.textContent=n.value.length+"/30";zl.classList.toggle("voll",n.value.length>=30)};setTimeout(()=>{n.after(zl);zz()},0);n.addEventListener("input",zz);')
once('from=Math.max(0,i-24);', 'from=(v=>{if(!v)return 0;const k=r.text.indexOf(" ",v);return k>=0&&k<i?k+1:v})(Math.max(0,i-24));')
once('sm.append((from?"…":"")', 'sm.append((from?"… ":"")')
once('$("nohits").textContent=q?_T("Nichts gefunden."):', '$("nohits").classList.toggle("leer15",!!q);if(q)leer15($("nohits"),"search",_T("Nichts gefunden"),_T("Versuch es mit einem anderen Wort."));else $("nohits").textContent=')
once('$("erstn").textContent=who(c.id);', '$("erstn").textContent=who(c.id);$("erstn").classList.toggle("id15",who(c.id)===c.id);')
once('+(group&&!li.mine?who(li.peer)+": ":"")+preview(li))}', '+(group&&!li.mine?who(li.peer)+": ":""),...pv15(li))}')

# ---------------------------------------------------------------- 5. Dateien: gleicher Weg wie Videos
once('heard={},typ={};', 'heard={},typ={},DATEI="\\u0000file:",FTXT="📎 Datei. Öffne die neueste Version von One Message Secret, um sie zu bekommen.",FMAX=20,isDat=r=>!!r&&typeof r.text==="string"&&r.text.startsWith(DATEI);')
once('x.n>0&&x.n<=VMAX&&', 'x.n>0&&x.n<=FMAX&&')
once('m:x.i===0&&typeof x.m==="string"&&x.m.length<40000?x.m:""}', 'm:x.i===0&&typeof x.m==="string"&&x.m.length<40000?x.m:"",f:x.i===0&&typeof x.fm==="string"&&x.fm.length<2000?x.fm:""}')
once('if(p.i!==0||!p.m||ks.length', 'if(p.i!==0||!(p.f||p.m&&p.n<=VMAX)||ks.length')
once('v={n:p.n,m:p.m,c:0,at:Date.now()};', 'v={n:p.n,...(p.f?{f:p.f}:{m:p.m}),c:0,at:Date.now()};')
once('    let m=null;try{m=vidMeta(JSON.parse(v.m))}catch{}', '    if(v.f){let q=null;try{q=datMeta(JSON.parse(v.f))}catch{}if(!q||await sha64(d)!==q.x||Math.floor(d.length*3/4)-(d.endsWith("==")?2:d.endsWith("=")?1:0)!==q.s)return null;await bigPut("v",k,d);return DATEI+JSON.stringify(q)}\n    let m=null;try{m=vidMeta(JSON.parse(v.m))}catch{}')
once('const data=await bigGet("v",rec.mid),m=rec.text.slice(VIDEO.length);if(!data)throw new Error(_T("Das Video ist nicht mehr auf diesem Gerät."));', 'const dat=isDat(rec),data=await bigGet("v",rec.mid),m=rec.text.slice((dat?DATEI:VIDEO).length);if(!data)throw new Error(dat?_T("Die Datei ist nicht mehr auf diesem Gerät."):_T("Das Video ist nicht mehr auf diesem Gerät."));')
once('...(i?{}:{m})})', '...(i?{}:dat?{fm:m}:{m})})')
once('m=el&&vidInfo(el.rec);if(d)d.textContent=vprog[mid]||(m?recFmt(m.d):"")}', 'dt=el&&isDat(el.rec)&&datInfo(el.rec),m=el&&!dt&&vidInfo(el.rec);if(d)d.textContent=vprog[mid]||(dt?datSub(dt):m?recFmt(m.d):"")}')
once('if(isVid(rec))await vidParts(c,rec,peer);', 'if(isVid(rec)||isDat(rec))await vidParts(c,rec,peer);')
once('+(isVid(rec)?VTXT:rec.text);', '+(isVid(rec)?VTXT:isDat(rec)?FTXT:rec.text);')
once('  if(!r.text.startsWith("\\u0000")&&r.text.length>TEXTMAX)', '  if(r.text===FTXT&&mineOk(f))r.text=await vidJoin(f,r.u).catch(()=>null)||_T("📎 Datei (nicht vollständig angekommen)");\n  if(!r.text.startsWith("\\u0000")&&r.text.length>TEXTMAX)')
once('  if(isVid(r))return _T("🎬 Video");{', '  if(isVid(r))return _T("🎬 Video");if(isDat(r)){const m=datInfo(r);return "📎 "+(m?m.n:_T("Datei"))}if(!isText(r)&&!NUN15.test(r.text))return _T("Neue Art von Nachricht");{')
once('const snippet=el=>{const r=el.rec;if(!r)return "";if(isVid(r))return _T("🎬 Video");', 'const NUN15=/^\\u0000(img|voice|card|once|video|file):/;\nconst snippet=el=>{const r=el.rec;if(!r)return "";if(isVid(r))return _T("🎬 Video");if(isDat(r)||!isText(r)&&!NUN15.test(r.text))return preview(r);')
once('if(t.startsWith(VIDEO))t="[Video]";', 'if(t.startsWith(DATEI))t="[Datei]";else if(t.startsWith(VIDEO))t="[Video]";')
once('    }else if(isVid(rec)){el.append(...vidEl(rec));', '    }else if(isDat(rec)){el.append(datEl(rec));el.classList.add("dat15");\n    }else if(isVid(rec)){el.append(...vidEl(rec));')
once('async function saveOut(blob,what,ext){', 'async function saveOut(blob,what,ext,name,vor){')
once('text:_T("Es liegt dann unverschlüsselt auf deinem Handy. Andere Apps und deine Cloud können es sehen.")', 'text:(vor||"")+_T("Es liegt dann unverschlüsselt auf deinem Handy. Andere Apps und deine Cloud können es sehen.")')
once('const f=new File([blob],what+"-"+randomId()', 'const f=new File([blob],name||what+"-"+randomId()')

# Unbekannte Steuerzeilen nie roh zeigen, Gruppen-Hinweise nur von der Person, die sie betrifft
once('      fillText(t,rec.text,c.gid);\n', '      if(!isText(rec)){t.textContent=_T("Neue Art von Nachricht. Bitte aktualisiere die App.");t.className="still15"}else fillText(t,rec.text,c.gid);\n')
once('hat die Gruppe verlassen)$/.test(rec.text))el.classList.add("sys")}', 'hat die Gruppe verlassen)$/.test(rec.text)&&sys15(c,rec))el.classList.add("sys")}')
once('const refOf=rec=>', 'function sys15(c,rec){const w=rec.mine?me.id:rec.peer,g=(me.groups||{})[c.gid],m=/^([A-Z0-9]{8}) hat die Gruppe verlassen$/.exec(rec.text);return m?m[1]===w:!!g&&(isAdm(g,w)||g.members[0]===w)}\nconst refOf=rec=>')

# ---------------------------------------------------------------- 6. Rückgängig
once('''    if(!d.dataset.sure){d.dataset.sure="1";d.lastChild.textContent=_T("Sicher?");return}
    try{await delMsgs((await chatMsgs(key)).map(r=>r.mid))}catch(err){fail(err)}
    delete lastInfo[key];draft(key,"");me.unread={...me.unread,[key]:0};if(!group){''', '''    try{await chatWeg15(key,!!group)}catch(err){return fail(err)}
    if(!group){''')
once('delete me.arch[key]}}save();close();list();\n  };', 'delete me.arch[key]}}save();if(!group)await zeileWeg15(wrap);close();list();\n  };')
once('_T(" werden auf diesem Gerät gelöscht. Das lässt sich nicht rückgängig machen."),ok:_T("Chat leeren")', '_T(" werden auf diesem Gerät gelöscht."),ok:_T("Chat leeren")')
once('''  try{await delMsgs((await chatMsgs(c.id)).map(r=>r.mid))}catch(err){fail(err)}
  delete lastInfo[c.id];draft(c.id,"");$("text").value="";
  me.unread={...me.unread,[c.id]:0};save();''', '''  try{await chatWeg15(c.id,true)}catch(err){return fail(err)}
  $("text").value="";save();''')
once('$("infonote").textContent=_T("Chat auf diesem Gerät geleert.");done(_T("Chat geleert."));', 'fillInfo();')

once('try{await delMsgs([el.rec.mid]);dropBubble(el.rec.mid);done(_T("Bei dir gelöscht."))}catch(err){fail(err)}', 'try{await msgWeg15(c,el.rec)}catch(err){fail(err)}')

# ---------------------------------------------------------------- 7. Notfall-Code: Argon2id, das Feld ist immer gefüllt
once('async function panicHash(code,salt){', 'async function panicHash(code,salt,v){if(v===2)return b64(await OMC.argon2id({password:"onemessage-panic|"+code,salt:un64(salt),parallelism:1,iterations:3,memorySize:65536,hashLength:32,outputType:"binary"}));')
once('try{return await panicHash(code,p.s)===p.h}catch{return false}}', 'try{return await panicHash(code,p.s,p.v)===p.h}catch{return false}}\n// Ohne Notfall-Code steht dort Zufall. So sieht man dem Gerät nicht an, ob es einen gibt. Ob er wirklich gesetzt ist, steht nur im Tresor.\nfunction panicLeer(){me.panic={v:2,s:b64(crypto.getRandomValues(new Uint8Array(16))),h:b64(crypto.getRandomValues(new Uint8Array(32)))};me.panicOn=false}')
once('  me.fails=0;me.blockedUntil=0;me.calcFails=0;save();', '  if(!me.panic)panicLeer();else if(me.panicOn===undefined)me.panicOn=true;\n  me.fails=0;me.blockedUntil=0;me.calcFails=0;save();')
once('$("panicstate").textContent=me.panic?_T("An"):_T("Aus");$("panicoff").hidden=!me.panic}', '$("panicstate").textContent=me.panicOn?_T("An"):_T("Aus");$("panicoff").hidden=!me.panicOn}')
once('if(code.length<4)throw new Error(_T("Der Notfall-Code braucht mindestens 4 Zeichen."));', 'if(code.length<6)throw new Error(_T("Der Notfall-Code braucht mindestens 6 Zeichen."));')
once('me.panic={s:salt,h:await panicHash(code,salt)};save();', 'me.panic={v:2,s:salt,h:await panicHash(code,salt,2)};me.panicOn=true;save();')
once('delete me.panic;save();flushSave();panicUi();', 'panicLeer();save();flushSave();panicUi();')
once('ok:!!me.panic,v:me.panic?_T("An"):_T("Aus")', 'ok:!!me.panicOn,v:me.panicOn?_T("An"):_T("Aus")')
once('"pdev","panic","fails"', '"pdev","panic","panicOn","fails"')
# Erst das Passwort, dann der Notfall-Code: richtiges Entsperren bleibt so schnell wie vorher
once('  if(me&&me.panic&&await panicHit($("pin").value))return panicWipe();\n  const wait=Math.ceil(((me.blockedUntil||0)-Date.now())/1000);\n  if(wait>0)return', '  const wait=Math.ceil(((me.blockedUntil||0)-Date.now())/1000);\n  if(wait>0&&await panicHit($("pin").value))return panicWipe();\n  if(wait>0)return')
once('  catch(err){\n    me.fails=(me.fails||0)+1;', '  catch(err){\n    if(await panicHit($("pin").value))return panicWipe();\n    me.fails=(me.fails||0)+1;')
once('async function readQuick(code){\n  if(me&&me.panic&&await panicHit(code)){await panicWipe();throw new Error("…")}\n', 'async function readQuick(code){try{return await readQuick0(code)}catch(e){if(await panicHit(code)){await panicWipe();throw new Error("…")}throw e}}\nasync function readQuick0(code){\n')
once('$("error").textContent="";const w=wrongWait();if(w>0)return', '$("error").textContent="";const w=wrongWait();if(w>0&&pinBuf&&await panicHit(pinBuf))return panicWipe();if(w>0)return')

# ---------------------------------------------------------------- 8. Umzugs-Datei so stark wie die Sicherung, ohne ID im Namen
once('crypto.getRandomValues(new Uint8Array(12))].map(x=>MOVEABC[x%32])', 'crypto.getRandomValues(new Uint8Array(16))].map(x=>MOVEABC[x%32])', s.count('crypto.getRandomValues(new Uint8Array(12))].map(x=>MOVEABC[x%32])'))
once('crypto.subtle.encrypt({name:"AES-GCM",iv},await moveKey(code,salt),enc.encode(pack))', 'crypto.subtle.encrypt({name:"AES-GCM",iv,additionalData:enc.encode("OMMOVE2")},await moveKey2(code,salt),enc.encode(pack))')
once('const head=enc.encode("OMMOVE1"),file=', 'const head=enc.encode("OMMOVE2"),file=')
once('moveName="OneMessageSecret-Umzug-"+me.id+".onemessage";', 'moveName="OneMessageSecret-Umzug.onemessage";')
once('let moveBlob=null,moveName="";', 'const moveKey2=(code,salt)=>pwKey("onemessage-move2|"+code.replace(/[^A-Z0-9]/g,""),salt);\nlet moveBlob=null,moveName="";')
once('const bak=head==="OMSAVE1";', 'const bak=head==="OMSAVE1",um2=head==="OMMOVE2";')
once('if(!bak&&head!=="OMMOVE1")', 'if(!bak&&!um2&&head!=="OMMOVE1")')
once('if(code.length!==(bak?16:12))throw new Error(bak?_T("Der Sicherungs-Code hat 16 Zeichen."):_T("Der Umzugs-Code hat 12 Zeichen."));', 'if(code.length!==(bak||um2?16:12))throw new Error(bak?_T("Der Sicherungs-Code hat 16 Zeichen."):um2?_T("Der Umzugs-Code hat 16 Zeichen."):_T("Der Umzugs-Code hat 12 Zeichen."));')
once('bak?{name:"AES-GCM",iv,additionalData:enc.encode("OMSAVE1")}:{name:"AES-GCM",iv},await (bak?saveKey:moveKey)(code,salt)', 'bak||um2?{name:"AES-GCM",iv,additionalData:enc.encode(head)}:{name:"AES-GCM",iv},await (bak?saveKey:um2?moveKey2:moveKey)(code,salt)')
once('    const msgs=mvIn(pack.msgs||[]),outs=mvIn(pack.out||[]);', '    {let st=null;try{st=JSON.parse(pack.store)}catch{}const T=x=>typeof x==="string";if(!st||typeof st!=="object"||!T(st.id)||!/^[A-Z0-9]{8}$/.test(st.id)||!T(st.salt)||!T(st.iv)||!T(st.locked))throw new Error(_T("Die Datei ist beschädigt."))}\n    const msgs=mvIn(pack.msgs||[]),outs=mvIn(pack.out||[]);')

# ---------------------------------------------------------------- 9. Version, Texte, Prüfsummen
s, n = re.subn(r"([Vv]ersion) 1\.4\.1", r"\1 1.5", s); assert n == 10, n
once('id="version" data-build="9"', 'id="version" data-build="10"')
T = json.loads(lies("englisch15.json"))
m = re.search(r'"Falsche PIN\.":"[^"]*",', s); assert m
J = lambda x: json.dumps(x, ensure_ascii=False)
en = s[s.index("const EN=new Map("):]; en = en[:en.index("\n")]
s = s[:m.end()] + "".join(J(a) + ":" + J(b) + "," for a, b in T.items() if J(a) + ":" not in en) + s[m.end():]
once("// Startbild ausblenden, sobald die App steht\n", lies("app15.js") + "// Startbild ausblenden, sobald die App steht\n")
body = s[s.index("<body"):s.index("<script>", s.index("<body"))]
ids = re.findall(r'\sid="([^"]+)"', body); assert len(ids) == len(set(ids)), "doppelte Kennung"
blocks = re.findall(r"<script>(.*?)</script>", s, re.S); assert len(blocks) == 6
h = " ".join("'sha256-" + base64.b64encode(hashlib.sha256(b.encode()).digest()).decode() + "'" for b in blocks)
s, n = re.subn(r"script-src (?:'sha256-[A-Za-z0-9+/=]+' ?)+'wasm-unsafe-eval';", f"script-src {h} 'wasm-unsafe-eval';", s); assert n == 1
open(out, "w", encoding="utf-8").write(s)
print("index.html", hashlib.sha256(s.encode()).hexdigest(), len(s))
