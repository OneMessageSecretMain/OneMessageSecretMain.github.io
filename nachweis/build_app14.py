#!/usr/bin/env python3
"""Version 1.4 auf Basis der 1.3-Ausgabe: Feinschliff überall.
Gruppen, neue ID, neuer Kontakt, Sicherheitsstatus, Fenster, Hinweise, Nachrichten, Umfragen, Fotos.
Behoben: Beim Aufnehmen standen alle Knöpfe gleichzeitig in der Leiste; lange Namen schoben die Lupe aus dem Bild.
Aufruf: build_app14.py <index.html aus build_app13> <ausgabe/index.html>"""
import base64, hashlib, json, os, re, sys
src, out = sys.argv[1:3]
D = os.path.dirname(os.path.abspath(__file__))
s = open(src, encoding="utf-8").read()
def once(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:110]); s = s.replace(old, new)
def span(a, z, new):
    """Ersetzt alles von a bis z (z gehört dazu)."""
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); i = s.index(a); j = s.index(z, i) + len(z); alt = s[i:j]; s = s[:i] + new + s[j:]; return alt
def ic(n, c="ic"): return f'<svg class="{c}" aria-hidden="true"><use href="#i-{n}"/></svg>'
NX = ic("next", "ic nx")
def z14(ico, t, sm="", attr="", w="", c="", tag="button"):
    return f'<{tag} class="z14{c}"{" type=" + chr(34) + "button" + chr(34) if tag == "button" else ""}{" " + attr if attr else ""}><i>{ic(ico)}</i><span>{t}{"<small>" + sm + "</small>" if sm else ""}</span>{w}{NX if tag != "div" else ""}</{tag}>'

# ---------------------------------------------------------------- 1. Aussehen
def teile(t, z=","):
    r, d, a = [], 0, ""
    for ch in t:
        if ch in "([": d += 1
        if ch in ")]": d -= 1
        if ch == z and not d: r.append(a); a = ""
        else: a += ch
    return r + [a]
V = ":is(#_a#_b#_c#_d#_e#_f#_g#_h,html)"
css = re.sub(r"/\*.*?\*/", "", open(os.path.join(D, "app14.css"), encoding="utf-8").read(), flags=re.S)
regeln = []
for sel, body in re.findall(r"([^{}]*)\{([^{}]*)\}", css):
    neu = []
    for x in teile(sel.strip()):
        x = x.strip()
        if x.startswith(":HELL"): x = "html[data-theme=light]" + x[5:]
        neu.append("html" + V + x[4:] if x.startswith("html") else V + " " + x)
    regeln.append(",".join(neu) + "{" + ";".join(d.strip() + "!important" for d in teile(body, ";") if d.strip()) + "}")
regeln += ["@keyframes auf14{from{transform:translateY(100%)}to{transform:none}}", "@keyframes grund14{from{background-color:transparent}}",
 "@keyframes plus14{from{opacity:0;transform:translateY(16px) scale(.92)}}", "@keyframes knopf14{from{opacity:0;transform:translateY(22px) scale(.7)}}",
 "@keyframes links14{from{opacity:0;transform:translateX(-70px)}}", "@keyframes rechts14{from{opacity:0;transform:translateX(70px)}}",
 "@keyframes haken14{0%{transform:scale(0)}60%{transform:scale(1.25)}100%{transform:none}}", "@keyframes text14{from{opacity:0;transform:translateY(14px)}}"]
RUHIG = "#fen14 .fbox,#confirm .cfbox,#pksheet,.cpsheet,#pollform,.assheet,#fen14,#confirm,#picker,#cardpick,#pollbox,#addsheet,#plusmenu,#plusmenu button,#chatempty *"
R2 = V.replace("#_h", "#_h#_i") + " :is(" + RUHIG + "){animation:none!important}"
regeln += ["@media (prefers-reduced-motion:reduce){" + R2 + "}", "@@CALM@@"]
regeln.append(":is(" + "".join("#_" + c for c in "abcdefghijk") + ",html) [hidden]{display:none!important}")
calm = re.search(r"(?:html|:root|body)[^\s{},]*calm[^\s{},]*", s); assert calm, "Kennzeichen für ruhige Animationen fehlt"
CALM = calm.group(0)
regeln[regeln.index("@@CALM@@")] = CALM + V.replace("#_h", "#_h#_i").replace(",html)", ",*)") + " :is(" + RUHIG + "){animation:none!important}"
once("</style>", "/* ---------- Feinschliff überall (Version 1.4) ---------- */\n" + "\n".join(regeln) + "\n</style>")

# ---------------------------------------------------------------- 2. Seiten
# Neue ID in zwei Schritten
alt = span('<section id="setup" hidden>', "</section>", "@@SETUP@@")
assert re.findall(r'id="(\w+)"', alt) == ["setup", "create", "newname", "pin1", "pwmeter", "pwlabel", "pin2"], re.findall(r'id="(\w+)"', alt)
once("@@SETUP@@", f'''<section id="setup" hidden>
<div class="kopf14"><button type="button" id="suback" class="rund14" aria-label="Zurück">{ic("back")}</button></div>
<form id="create">
<div id="su1"><h1 class="tt14 gross14">Wie heißt du?</h1><p class="sub14">Name und Bild sehen nur deine Kontakte.</p>
<button type="button" id="supic" class="bild14" aria-label="Profilbild wählen">{ic("user")}<b>{ic("photo")}</b></button>
<input id="newname" type="text" placeholder="Dein Name" maxlength="30" autocomplete="off" aria-label="Dein Name, freiwillig" enterkeyhint="next">
<div class="unten"><button type="button" id="sugo" class="kn14 gruen">Weiter</button><button type="button" id="suskip" class="kn14 ohne">Ohne Namen weiter</button></div></div>
<div id="su2" hidden><h1 class="tt14 gross14">Wähle ein Passwort</h1><p class="sub14">Merk es dir gut. Niemand kann es zurücksetzen, auch wir nicht.</p>
<input id="pin1" type="password" placeholder="Passwort (8 bis 36 Zeichen)" minlength="8" maxlength="36" required autocomplete="new-password">
<div id="pwmeter" aria-hidden="true"><i></i></div><small id="pwlabel">Wähle ein starkes Passwort.</small>
<input id="pin2" type="password" placeholder="Noch einmal eingeben" minlength="8" maxlength="36" required autocomplete="new-password">
<div class="unten"><button class="main">ID erstellen</button></div></div>
</form><input id="supicfile" type="file" accept="image/*" hidden>
</section>''')
once('...(nm?{profile:{n:nm,p:"",v:randomId()}}:{})', '...(nm||pic14?{profile:{n:nm,p:pic14?pic14.p:"",...(pic14?{g:pic14.g}:{}),v:randomId()}}:{})')
# Deine ID ist fertig
span('<p class="sub1">Das ist deine ID. Gib sie Freunden, dann können sie dir schreiben.</p>', '<button id="wgo"', f'''<p class="sub1">Das ist deine ID. Gib sie weiter, dann können Freunde dir schreiben.</p>
<div class="idcard"><div id="wqr14"></div><b id="wid"></b><div class="wacts"><button id="wcopy" type="button">{ic("copy")}<span>Kopieren</span></button><button id="wshare" type="button">{ic("send2")}Teilen</button><button id="wqr" type="button">QR-Code</button></div></div>
<button id="wgo"''')
# ID hierher holen
alt = span('<div id="moveinbox" hidden', "</div></div></div>", "@@MV@@"); assert re.findall(r'id="(\w+)"', alt) == ["moveinbox", "mvt", "mvfile", "mvfilename", "mvcode", "mvno", "mvgo"]
once("@@MV@@", f'''<div id="moveinbox" hidden role="dialog" aria-labelledby="mvt"><div class="cfbox"><div class="kopf14"><button type="button" id="mvno" class="rund14" aria-label="Zurück">{ic("back")}</button></div><h2 id="mvt" class="tt14 gross14">Hol deine ID hierher</h2>
<div id="mv1" class="g14">{z14("phone", "Mein altes Handy ist da", "ID und Chats ziehen mit um", 'id="mvalt"')}{z14("save", "Mein Handy ist weg", "Mit deiner Sicherung, ohne Chats", 'id="mvweg"')}</div>
<div id="mv2" hidden><p id="mvtx"></p><label class="filepick"><input id="mvfile" type="file" accept=".onemessage,application/octet-stream,*/*"><span id="mvfilename">Datei auswählen</span></label><input id="mvcode" placeholder="Code zur Datei" autocomplete="off" autocapitalize="characters" spellcheck="false"><button type="button" id="mvgo" class="main">Weiter</button></div></div></div>''')
# Fenster und ganze Seite
once('<div id="confirm" hidden', f'''<div id="seite14" hidden role="dialog" aria-modal="true"><div class="kopf14"><button type="button" id="s14back" class="rund14" aria-label="Zurück">{ic("back")}</button><h1 id="s14t" class="tt14"></h1></div><div id="s14in"></div><button type="button" id="s14go" class="kn14"></button></div>
<div id="fen14" hidden role="dialog" aria-modal="true"><div class="fbox"></div></div>
<div id="confirm" hidden''')
once('<div id="cplist"></div>', f'<label class="search" id="cpq" hidden>{ic("search")}<input id="cpqi" type="search" placeholder="Suchen" autocomplete="off" enterkeyhint="search"></label><div id="cplist"></div>')
# „Neu“
span('<div class="asquick">', "</div>", f'<div class="g14">{z14("scan", "QR-Code scannen", "Den Code deines Kontakts", chr(105) + "d=" + chr(34) + "asscan" + chr(34))}{z14("qr", "Mein QR-Code", "Zeigen oder teilen", "id=" + chr(34) + "asmyqr" + chr(34))}{z14("users", "Neue Gruppe", "Bis 15 Personen", "id=" + chr(34) + "asgroup" + chr(34))}</div>')
once('<input id="friend" placeholder="ID oder Prüf-Link"', '<input id="friend" placeholder="ID eingeben"')
# Leere Seiten
once('<p><b>Noch keine Chats</b>Füge jemanden hinzu, dann könnt ihr loslegen.</p>', '<p><b>Mit wem willst du schreiben?</b>Gib deine ID weiter oder füge jemanden mit seiner ID hinzu.</p>')
span('<button type="button" class="pillbtn" id="ecadd">', "</button>", f'<button type="button" class="pillbtn" id="ecadd">{ic("userplus")}Hinzufügen</button><button type="button" class="pillbtn soft" id="ecshare">{ic("send2")}ID teilen</button>')
span('<p class="nohits" id="nostars" hidden>', "</p>", f'<div class="leer14" id="nostars" hidden><i>{ic("star")}</i><b class="tt14">Noch nichts gemerkt</b><p>Halte eine Nachricht gedrückt und tippe auf „Merken“. Löschst du den Chat, ist sie auch hier weg.</p></div>')
# Daten und Speicher
i = s.index('<div class="stats"><div class="stat">'); j = s.index('<p id="datanote">', i); alt = s[i:j]; assert re.findall(r'id="(\w+)"', alt) == ["msgcount", "contactcount", "blockcount", "clearall"]
s = s[:i] + f'''<div class="g14">{z14("chat", "Nachrichten", w='<em id="msgcount">…</em>', tag="div")}{z14("users", "Kontakte", w='<em id="contactcount">…</em>', tag="div")}{z14("ban", "Blockiert", w='<em id="blockcount">0</em>', tag="div")}</div>
<p class="still14">Alles liegt verschlüsselt nur auf diesem Handy. Verlierst du es, sind die Chats weg. Auch der Server kann sie nicht zurückholen.</p>
<div class="group" style="margin-top:20px"><button class="row nav" type="button" data-open="sichern"><i class="ai ">{ic("save")}</i><span>ID sichern<small>Kontakte und Gruppen behalten</small></span>{ic("next")}</button></div>
<div class="group"><button class="row nav rot13" id="clearall" type="button"><i class="ai red">{ic("trash")}</i><span>Alle Chats leeren</span></button></div>
''' + s[j:]
once('$("clearall").lastChild.textContent=_T("Alle Chats auf diesem Gerät leeren");', '')
# Konto: Sicherung bekommt eine eigene Seite
a = s.index('<details class="fold" id="savebox">'); z = s.index("</details>", a) + 10; box = s[a:z]
s = s[:a] + f'<button class="row nav" type="button" data-open="sichern"><i class="ai ">{ic("save")}</i><span>ID sichern<small id="savestate"></small></span>{ic("next")}</button>' + s[z:]
form = box[box.index('<form id="saveform"'):box.index("</form>") + 7]; fertig = box[box.index('<div id="saveready"'):box.index("</details>")]
once('placeholder="Passwort zur Bestätigung"', 'placeholder="Passwort zur Bestätigung"', 3 + s.count('placeholder="Passwort zur Bestätigung"') - 3)
seite = f'''<div data-page="sichern" hidden><button class="up" type="button" data-open="konto">{ic("back")}Konto und Sicherung</button><h1>ID sichern</h1>
<details id="savebox"><summary></summary><div class="vor14"><p class="lead14">Geht dein Handy verloren, bekommst du damit deine ID zurück.</p><ul class="g14 liste14"><li>{ic("check")}ID und Name</li><li>{ic("check")}Kontakte und Prüfungen</li><li>{ic("check")}Gruppen und Einstellungen</li><li class="nein">{ic("x")}Chats sind nicht dabei</li></ul></div>
{form.replace("Passwort zur Bestätigung", "Dein Passwort")}<p class="still14 vor14">Du bekommst eine Datei und einen Code. Zum Zurückholen brauchst du beides und dein Passwort.</p>
{fertig}</details></div>
'''
k = s.index('<div data-page="data"'); s = s[:k] + seite + s[k:]
once('go:()=>{page("konto");setTimeout(()=>{const b=$("savebox");if(b){b.open=true;b.scrollIntoView({block:"center",behavior:"smooth"})}},380)}', 'go:()=>page("sichern")')
once('if(name==="konto"){saveState();$("savebox").open=false;', 'if(name==="sichern"||name==="data")saveState();if(name==="konto"){saveState();')
once(f'{ic("key")}<span>Konto und Sicherung</span>', f'{ic("key")}<span>Konto und Sicherung</span><em id="mesi" hidden>Sichern</em>')
# Sicherheitsstatus
a = s.index("<h2>Deine Verbindungen</h2>", s.index('<div data-page="secstat"')); z = s.index('<div class="group"><button class="row nav" type="button" id="secreport">', a)
s = s[:a] + f'<h2 id="st_tunh" hidden>Das kannst du tun</h2><div class="g14" id="st_tun" hidden></div><h2>Das schützt dich schon</h2><div class="g14" id="st_ok"></div><h2 id="st_fehlth" hidden>Das fehlt noch</h2><div class="g14" id="st_fehlt" hidden></div>\n<details class="auf14" id="ssmore" style="margin-top:14px"><summary class="g14">{z14("doc", "Einzelheiten und Nachweise", tag="span")}</summary>' + s[a:z] + "</details>" + s[z:]
# Über die App
a = s.index('<div class="hero"><img class="logo" alt=""><b>One Message Secret</b>'); f0 = s.index('<div class="feats">', a); z = s.index("</div>\n<h2>Rechtliches</h2>", a) + 6; alt = s[a:z]
feats = alt[alt.index('<div class="feats">'):alt.index('<div class="callout warn">')].strip()
s = s[:a] + f'''<div class="hero14"><img class="logo" alt=""><b class="tt14">One Message Secret</b><span>Testversion 1.4</span></div>
<div class="g14"><details class="auf14"><summary>{z14("lock", "So schützt dich die App", "In vier Punkten erklärt", tag="span")}</summary>{feats}</details>{z14("eye", "Was der Server sieht", "Und was nicht", 'data-open="meta"')}{z14("shield", "Sicherheitsstatus", "Noch nicht von einer Fachfirma geprüft", 'data-open="secstat"')}</div>''' + s[z:]
# Gruppe, neuer Kontakt, Chat
once('<div id="info" hidden>\n<div class="kopf">', '<div id="info" hidden>\n<button type="button" id="gedit14" hidden>Bearbeiten</button><div class="kopf">')
once('<div id="chatempty" hidden>', f'''<div id="erst14" hidden><span class="avatar" id="erstav"></span><h2 id="erstn" class="tt14"></h2><p>Prüft kurz, ob ihr wirklich miteinander schreibt. Das macht ihr nur einmal.</p><div class="g14">{z14("scan", "Wir sind zusammen", "Kurz den QR-Code scannen", 'id="erstja"')}{z14("key", "Wir sind nicht zusammen", "Prüfcode woanders schicken", 'id="erstnein"')}</div><span class="nur14" id="erst1"></span><button type="button" class="textbtn" id="ersttofu">Wir kennen uns nur hier</button></div>
<div id="chatempty" hidden>''')
once('<em id="rechint">', '<div id="recw" aria-hidden="true"></div><em id="rechint">')
once('<label class="one"><span>Nur einmal ansehen<small>Nach dem Öffnen gelöscht, auch bei dir.</small></span>', f'<label class="one">{ic("eye")}<span>Einmal</span>')
once('id="ppone"', 'id="ppone" aria-label="Nur einmal ansehen"')

# ---------------------------------------------------------------- 3. Code
once('else if(group)a.innerHTML=icon("users");', 'else if(group)grav14(a,key,group);')
once('else a.textContent=[...who(key)].slice(0,2).join("").toUpperCase();', 'else bu14(a,who(key));')
once('sm.textContent=(from?"…":"")+r.text.slice(from,i)+r.text.slice(i,i+q.length)+r.text.slice(i+q.length,i+q.length+60);', 'sm.append((from?"…":"")+r.text.slice(from,i),Object.assign(document.createElement("mark"),{textContent:r.text.slice(i,i+q.length)}),r.text.slice(i+q.length,i+q.length+60));')
once('a.tabIndex=0;a.textContent=u;', 'a.tabIndex=0;link14(a,u,ok);')
once('const sp=document.createElement("span");sp.textContent=t;box.append(sp);\n  box.classList.toggle("ready"', 'const sp=document.createElement("span");once14(sp,t);box.append(sp);\n  box.classList.toggle("ready"')
once('_T("Foto · einmal ansehen")', '_T("Einmal-Foto · antippen zum Ansehen")')
once("""'"/></svg>';\n  const sp=document.createElement("span");once14""", """'"/></svg>';\n  const sp=document.createElement("span");once14""")
once('(rec.mine||!pic?"check":"eye")', '(rec.mine?opened?"check":"photo":pic?"eye":"check")')
a = s.index('const b=el.querySelector(".once span");if(b){'); z = s.index("}", s.index("b.textContent=", a)); alt = s[a:z]
neu = alt.replace("b.textContent=", "once14(b,", 1); k = neu.index("once14(b,"); e = neu.index(";", k) if ";" in neu[k:] else len(neu); s = s[:a] + neu[:e] + ")" + neu[e:] + s[z:]
once('_T("Geöffnet von ")', '_T("Einmal-Foto · geöffnet von ")', s.count('_T("Geöffnet von ")')); once(':_T("Geöffnet"))', ':_T("Einmal-Foto · geöffnet"))', s.count(':_T("Geöffnet"))'))
once('a.onplay=()=>{btn.innerHTML=icon("pause");', 'a.onplay=()=>{box.classList.add("lauf14");btn.innerHTML=icon("pause");')
once('a.onended=()=>{a.currentTime=0;draw()};', 'a.onended=()=>{a.currentTime=0;draw();box.classList.remove("lauf14")};')
# Fenster „Teilen / Weiterleiten / Auswahl“
def in_fn(kopf, alt, neu):
    global s
    i = s.index(kopf); k = s.index(alt, i); assert k - i < 1600, kopf; s = s[:k] + neu + s[k + len(alt):]
in_fn("function choose(title,text,opts){", '$("cardpick").hidden=false;', "cpAuf14(0);")
in_fn("function cardPick(){", '$("cardpick").hidden=false;', "cpAuf14(1);")
in_fn('$("fwdbtn").onclick=()=>{', '$("cardpick").hidden=false;', "cpAuf14(2);")
once('_T("Weiterleiten an")', '_T("Weiterleiten")'); once('_T("Es wird nicht angezeigt, von wem die Nachricht kam.")', '_T("Niemand sieht, von wem die Nachricht kam.")')
# Gruppenbild auch beim Anlegen
once('picking=0;const f=$("gpicfile").files[0],c=open;$("gpicfile").value="";if(!f||!c||!c.gid)return;\n  try{\n    const p=await avatarPhoto(f),g=me.groups[c.gid];', 'picking=0;const f=$("gpicfile").files[0],c=open;$("gpicfile").value="";if(!f||!c||!c.gid)return;\n  try{await gpicSend(c,await avatarPhoto(f))}catch(err){fail(err)}\n};\nasync function gpicSend(c,p){\n    const g=me.groups[c.gid];')
once('list();$("infonote").textContent=_T("Gruppenbild geändert.");\n  }catch(err){fail(err)}\n};', 'list();$("infonote").textContent=_T("Gruppenbild geändert.");\n}')
once('await post(open,_T("Gruppe „")+name+_T("“ erstellt"));', 'await post(open,_T("Gruppe „")+name+_T("“ erstellt"));if(gpic14){const p=gpic14,c=open;gpic14=null;if(c&&c.gid===gid)await gpicSend(c,p)}')
once('$("mvfilename").textContent=_T("Datei auswählen");$("moveinbox").hidden=false};', '$("mvfilename").textContent=_T("Datei auswählen");hol14("");$("moveinbox").hidden=false};')
once('$("mvno").onclick=()=>{$("moveinbox").hidden=true};', '$("mvno").onclick=()=>{if(!$("mv2").hidden)hol14("");else $("moveinbox").hidden=true};')
# Fehler: Beim Wechsel von einem Chat direkt in einen anderen blieb der Chat leer, bis die laufende Abfrage zurückkam
once('if(from==="chat"&&id==="home")return vt("back",()=>showRaw(id));', 'if(from==="chat"&&id==="home")return vt("back",()=>showRaw(id));\n  if(from==="chat"&&id==="chat"&&open){showRaw(id);return void render(open).catch(()=>{})}')
# Fehler: Beim Weiterleiten stand bei Gruppen die interne Kennung statt des Namens
once('t.textContent=id===me.id?_T("Du"):who(id);\n  if(sub){const s', 't.textContent=id===me.id?_T("Du"):(me.groups||{})[id]?me.groups[id].name:who(id);\n  if(sub){const s')
# Texte
once('_T("Zum Hinzufügen und Prüfen. Lass ihn von deinem Freund in One Message Secret scannen.")', '_T("Scannt euch gegenseitig, dann seid ihr beide geprüft.")')
once('note:_T("Wer ihn scannt, hat deinen Schlüssel gleich geprüft. Damit du ihn auch geprüft hast, scanne seinen QR-Code.")', 'note:""')
once('_T("Ein Update ist bereit. Die Unterschrift ist geprüft.")', '_T("Neue Version ist da")', 2)
once(">Version 1.3</p>", ">Version 1.4</p>"); once('id="version" data-build="7"', 'id="version" data-build="8"'); once("<small>Version 1.3</small>", "<small>Version 1.4</small>")
s = s.replace('Version 1.3 · ', 'Version 1.4 · ').replace('· Version 1.3', '· Version 1.4')
once('"Version 1.3":"Version 1.3"', '"Version 1.4":"Version 1.4","Testversion 1.4":"Test version 1.4"')
T = json.load(open(os.path.join(D, "englisch14.json"), encoding="utf-8"))
m = re.search(r'"Falsche PIN\.":"[^"]*",', s); assert m
J = lambda x: json.dumps(x, ensure_ascii=False)
en = s[s.index("const EN=new Map("):]; en = en[:en.index("\n")]
s = s[:m.end()] + "".join(J(a) + ":" + J(b) + "," for a, b in T.items() if J(a) + ":" not in en) + s[m.end():]
once("// Startbild ausblenden, sobald die App steht\n", open(os.path.join(D, "app14.js"), encoding="utf-8").read() + "// Startbild ausblenden, sobald die App steht\n")
body = s[s.index("<body"):s.index("<script>", s.index("<body"))]
ids = re.findall(r'\sid="([^"]+)"', body); assert len(ids) == len(set(ids)), "doppelte Kennung: " + str({x for x in ids if ids.count(x) > 1})
blocks = re.findall(r"<script>(.*?)</script>", s, re.S); assert len(blocks) == 6
hashes = " ".join("'sha256-" + base64.b64encode(hashlib.sha256(b.encode()).digest()).decode() + "'" for b in blocks)
s, n = re.subn(r"script-src (?:'sha256-[A-Za-z0-9+/=]+' ?)+'wasm-unsafe-eval';", f"script-src {hashes} 'wasm-unsafe-eval';", s); assert n == 1
open(out, "w", encoding="utf-8").write(s)
print("index.html", hashlib.sha256(s.encode()).hexdigest(), len(s))
