#!/usr/bin/env python3
"""Version 1.7 auf Basis der 1.6-Ausgabe: Notfallschutz als eigene Seite, Passwort vor dem Abschalten von Schutz, Internetverbindung
erforderlich, Sperren bei Inaktivität, Wartezeit unabhängig von der Uhr, einfache Passwörter abgelehnt, Chats bei allen Kontakten löschen,
neue Wortwahl (texte17.py). Server 1.3, sw.js unverändert.
Aufruf: build_app17.py <index.html aus build_app16> <ausgabe/index.html>"""
import base64, hashlib, json, os, re, sys
src, out = sys.argv[1:3]
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); sys.dont_write_bytecode = True
import texte17
s = open(src, encoding="utf-8").read()
lies = lambda n: open(os.path.join(D, n), encoding="utf-8").read()
def once(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:110]); s = s.replace(old, new)
I = lambda n: f'<svg class="ic" aria-hidden="true"><use href="#i-{n}"/></svg>'
J = lambda x: json.dumps(x, ensure_ascii=False)

# 1. Seite „Notfallschutz“, Löschen ganz unten in den Einstellungen, Zeile für die Sperre bei Inaktivität
a = s.index('<h2>Für den Notfall</h2><div class="group foldgrp"><details class="fold" id="panicbox">'); b = s.index('<h2>Mehr</h2>', a); alt = s[a:b]
def teil(von, bis): i = alt.index(von); return alt[i:alt.index(bis, i) + len(bis)]
panic = teil('<details class="fold" id="panicbox">', '</details>'); nk = teil('<button type="button" class="row nav" id="nk16">', '</button>'); hr = teil('<button type="button" class="row nav" id="hr16">', '</button>')
fp = teil('<button type="button" class="row nav" id="fp16">', '</button>'); ng = teil('<label class="row" id="ng16">', '</label>'); weg = teil('<button type="button" class="row nav rot13" id="panicnow">', '</button>')
def zeile(t, name, sub, wid):
    assert t.count(f'<span>{name}<small id="{wid}">Aus</small></span>') == 1, name
    return t.replace(f'<span>{name}<small id="{wid}">Aus</small></span>', f'<span>{name}<small>{sub}</small></span><em id="{wid}">Aus</em>')
nk = zeile(nk, "Notfall-Kontakte", "Können deine ID mit einem Code löschen", "nk16s"); hr = zeile(hr, "Stiller Hilferuf", "Benachrichtigt unbemerkt deine Kontakte", "hr16s")
fp = zeile(fp, "Falsche Passwörter", "Löscht die Daten nach zu vielen Versuchen", "fp16s"); panic = zeile(panic, "Notfall-Code", "Löscht alle Daten auf diesem Gerät", "panicstate")
nav = lambda i, ico, name, wid: f'<button type="button" class="row nav" id="{i}"><i class="ai">{I(ico)}</i><span>{name}<em id="{wid}">Aus</em></span>{I("next")}</button>'
s = s[:a] + '<h2>Notfall</h2><div class="group">' + nav("nf17", "shield", "Notfallschutz", "nf17s") + "</div>\n" + s[b:]
seite = f'''<div data-page="notfall" hidden><button class="up" type="button" data-open="security">{I("back")}Sicherheit</button><h1>Notfallschutz</h1>
<p class="still14">Schutz für den Fall, dass dein Gerät verloren geht oder gestohlen wird.</p>
<h2>Verlorenes Gerät</h2><div class="group foldgrp">{nk}{ng}</div>
<h2>Sperrbildschirm</h2><div class="group foldgrp">{panic}{hr}{fp}</div>
</div>
'''
i = s.index('<div data-page="expert" hidden>'); s = s[:i] + seite + s[i:]
i = s.index('<p class="foot"', s.index('data-page="main"')); s = s[:i] + f'<div class="group">{weg}</div>\n' + s[i:]
i = s.index('data-sel="lockAfter"'); j = s.index("</label>", i) + 8; s = s[:j] + nav("tm17", "moon", "Sperren bei Inaktivität", "tm17s") + s[j:]
once('$("fp16").onclick=fpSeite;', '$("fp16").onclick=()=>fpSeite();\n$("nf17").onclick=()=>page("notfall");')
s, n = re.subn(r'go:\(\)=>\{page\("security"\);(setTimeout\(\(\)=>\{const b=\$\("panicbox"\))', r'go:()=>{page("notfall");\1', s); assert n == 2, n
once('newDevWarn:"anmeldung fremdes gerät sicherung",', 'newDevWarn:"anmeldung fremdes gerät handy sicherung",')
once('el.closest("#sethits,#panicform,#blockedwrap,#supfpbox")', 'el.closest("#sethits,#panicform,#blockedwrap,#supfpbox")||el.id==="nf17"')

# 2. Schutz abschalten nur mit Passwort
once('for(const x of document.querySelectorAll("[data-set]"))x.onchange=()=>{me[x.dataset.set]=x.checked;', 'for(const x of document.querySelectorAll("[data-set]"))x.onchange=async()=>{if(x.dataset.set==="newDevWarn"&&!x.checked){x.checked=true;if(!await pwFrage(_T("Warnung ausschalten?"),PWT17(),_T("Ausschalten")))return;x.checked=false}me[x.dataset.set]=x.checked;')
once('for(const x of document.querySelectorAll("[data-sel]"))x.onchange=async()=>{\n', '''for(const x of document.querySelectorAll("[data-sel]"))x.onchange=async()=>{
  if(x.dataset.sel==="lockAfter"){const n=x.value,a=String(setting("lockAfter"));if(lang17(n)>lang17(a)){x.value=a;syncPicks();if(!await pwFrage(_T("Automatisches Sperren ändern?"),PWT17(),_T("Ändern")))return;x.value=n}}
''')
once('$("panicoff").onclick=async()=>{if(!await confirmBox({title:_T("Notfall-Code entfernen?"),text:_T("Danach löscht kein Code mehr alles auf der Sperre."),ok:_T("Entfernen")}))return;',
     '$("panicoff").onclick=async()=>{if(!await pwFrage(_T("Notfall-Code entfernen?"),_T("Danach löscht kein Code mehr alles auf der Sperre.")+" "+PWT17(),_T("Entfernen")))return;')
once('async()=>{await hrAus();seiteWeg14();', 'async()=>{if(!await pwFrage(_T("Hilferuf ausschalten?"),PWT17(),_T("Ausschalten")))return;await hrAus();seiteWeg14();')
once('  b.disabled=true;\n  try{\n    if(e.c){\n', '  if(h&&!await pwFrage(_T("Hilferuf ändern?"),PWT17(),_T("Ändern")))return;\n  b.disabled=true;\n  try{\n    if(e.c){\n')
# Blockieren oder zurückgenommene Prüfung nimmt niemandem mehr still den Platz: Entfernen geht nur auf der Seite, mit Passwort
once('const weg=(me.nk||[]).filter(k=>!gut16(k.id)||k.st==="weg");', 'const weg=(me.nk||[]).filter(k=>k.st==="weg");')
once('for(const [id,x] of Object.entries(h.l)){if(!gut16(id))continue;', 'for(const [id,x] of Object.entries(h.l)){if(!me.contacts[id])continue;')
once('Object.keys((h||{}).l||{}).filter(gut16)', 'Object.keys((h||{}).l||{}).filter(id=>me.contacts[id])')

# 3. Wartezeit unabhängig von der Uhr
once('const wrongWait=()=>Math.ceil(((me.blockedUntil||0)-Date.now())/1000);', 'const wrongWait=()=>{warteTick();return Math.ceil((me.waitLeft||0)/1000)};')
once('if(me.fails>=5)me.blockedUntil=Date.now()+Math.min(3600,30*2**(me.fails-5))*1000;save()}', 'if(me.fails>=5)me.waitLeft=Math.min(3600,30*2**(me.fails-5))*1000;save()}')
once('const wait=Math.ceil(((me.blockedUntil||0)-Date.now())/1000);', 'const wait=wrongWait();')
once('if(!hr&&me.fails>=5)me.blockedUntil=Date.now()+Math.min(3600,30*2**(me.fails-5))*1000;', 'if(!hr&&me.fails>=5)me.waitLeft=Math.min(3600,30*2**(me.fails-5))*1000;')
s = s.replace('me.blockedUntil=0;', 'me.waitLeft=0;')
s = s.replace('"fails","blockedUntil","calcFails"', '"fails","blockedUntil","waitLeft","calcFails"')
assert len(re.findall(r'blockedUntil', s)) <= 3, re.findall(r'.{40}blockedUntil.{40}', s)
once('_T("Zu viele Fehlversuche. Warte ")+wait+_T(" Sekunden.")', '_T("Zu viele Fehlversuche. Warte ")+wait+_T(" Sekunden und lass die App geöffnet.")')
once('_T("Zu viele Fehlversuche. Warte ")+w+_T(" Sekunden.")', '_T("Zu viele Fehlversuche. Warte ")+w+_T(" Sekunden und lass die App geöffnet.")')
# Automatisch sperren: auch eine zurückgestellte Uhr verhindert die Sperre nicht
once('let hiddenAt=0;', 'let hiddenAt=0,hiddenP=0;'); once('    hiddenAt=Date.now();if(setting("cover")', '    hiddenAt=Date.now();hiddenP=performance.now();if(setting("cover")')
once('if((wait>0&&hiddenAt&&Date.now()-hiddenAt>wait*1000)', 'if((wait>0&&hiddenAt&&(Math.max(Date.now()-hiddenAt,performance.now()-hiddenP)>wait*1000||Date.now()<hiddenAt-2000))')

# 4. Internetverbindung erforderlich: vor dem Öffnen, für jede Art zu entsperren
once('async function enter(secret){\n  openVault(secret);', 'async function enter(secret){\n  await netzTor();openVault(secret);')
once('fail(new Error(BIOFAIL))}\n}', 'fail(e&&e.netz?e:new Error(BIOFAIL))}\n}')
once('    const hr=await hrTry($("pin").value);\n', '    if(err&&err.netz){sb.disabled=false;return fail(err)}\n    const hr=await hrTry($("pin").value);\n')
once('catch(err){const hr=await hrTry(code);if(!hr&&err&&err.message===_T("Falsche PIN.")', 'catch(err){if(err&&err.netz)return fail(err);const hr=await hrTry(code);if(!hr&&err&&err.message===_T("Falsche PIN.")')
once('throw new Error(/Keine Verbindung/.test(e.message)?_T("Ohne Internet geht nur das Passwort."):e.message)', 'throw Object.assign(new Error(/Keine Verbindung/.test(e.message)?netz17()?_T("Keine Internetverbindung. Die App bleibt gesperrt, bis der Server erreichbar ist."):_T("Ohne Internet geht nur das Passwort."):e.message),{offline:/Keine Verbindung/.test(e.message)})')
once('if(!hr&&!/Internet/.test(err.message))countFail();', 'if(!hr&&!err.offline)countFail();')
once('"nkp","hrx","theme"', '"nkp","hrx","nkNet","theme"')

# 5. Einfache Passwörter und PINs, PIN bis 16 Ziffern
once('    if(pin!==$("pin2").value)', '    if(zuEinfach17(pin))throw new Error(_T("Dieses Passwort ist zu leicht zu erraten. Gut sind zum Beispiel vier zufällige Wörter."));\n    if(pin!==$("pin2").value)')
once('    if($("pw1").value!==$("pw2").value)', '    if(zuEinfach17($("pw1").value))throw new Error(_T("Dieses Passwort ist zu leicht zu erraten. Gut sind zum Beispiel vier zufällige Wörter."));\n    if($("pw1").value!==$("pw2").value)')
once('  if(p.length>=36)t=', '  if(p.length>=8&&zuEinfach17(p))[w,c,t]=[22,"var(--bad)",_T("Zu leicht zu erraten.")];if(p.length>=36)t=')
once(r'!/^\d{6,12}$/.test(c1))throw new Error(_T("Die PIN braucht 6 bis 12 Ziffern."));', r'!/^\d{6,16}$/.test(c1))throw new Error(_T("Die PIN braucht 6 bis 12 Ziffern."));' + '\n    if(m==="pin"&&pinEinfach17(c1))throw new Error(_T("Diese PIN ist zu leicht zu erraten."));')
once('if(pinBuf.length<12)', 'if(pinBuf.length<16)')

# 6. Neue Nachrichtenarten, Aufräumen, Texte im Speichern-Fenster
once('/^[qacxhji]$/', '/^[qacxhjigb]$/')
once('"hrFrom","nkAsk"])', '"hrFrom","nkAsk","nkWatch","nkAllTo","kal"])')
once('  const p=me&&me.nkp;if(!p||!Array.isArray(p.l)||!p.l.length)return false;', '  const p=me&&me.nkp;if(dicht||!p||!Array.isArray(p.l)||!p.l.length)return false;')
once('<b>Notfall-Kontakte</b>Dass du welche hast und wie viele, aber nicht, wer sie sind.', '<b>Notfall-Kontakte</b>Dass du welche hast und wie viele, aber nicht, wer sie sind. Löschst du auch die Chats bei allen Kontakten, fragen deren Apps ohne ihre ID nach.')

# 7. Neue Wortwahl: jeder Text an allen Stellen gleich, im Code und in der Wörterliste
EN = "const EN=new Map("; e0 = s.index(EN); e1 = s.index("\n", e0)
woerter = {json.loads(x): json.loads(y) for x, y in re.findall(r'("(?:[^"\\]|\\.)*"):("(?:[^"\\]|\\.)*")(?=[,}])', s[e0:e1])}
ZUSATZ = json.loads(lies("englisch17.json"))
umb = {t: texte17.neu(t) for t in woerter}; umb = {k: v for k, v in umb.items() if k != v}
fehlt = [t for t in texte17.GANZ if t not in woerter]; assert not fehlt, ("nicht in der App", fehlt)
kopf, mitte, ende = s[:e0], s[e0:e1], s[e1:]
esc = lambda t: J(t)[1:-1]
muster = re.compile("|".join(re.escape(x) for x in sorted({esc(k) for k in umb} | set(umb), key=len, reverse=True)))
def tausch(teil):
    def f(m):
        i, j = m.span(); v = teil[i - 1:i]; n = teil[j:j + 1]
        # ganze Texte: "…" im Code, >…< und Attribute im HTML
        if v == " " and n == "<" and teil[:i].rstrip(" ")[-1:] == ">": v = ">"
        if not (v in ('"', ">", "\n") and n in ('"', "<", "\n")): return m.group(0)
        t = m.group(0); r = umb.get(t); return r if r is not None and esc(r) == r else esc(umb[json.loads('"' + t + '"')]) if r is None else (esc(r) if v == '"' else r)
    return muster.sub(f, teil)
kopf, ende = tausch(kopf), tausch(ende)
def englisch(t):
    if t in texte17.GANZ and texte17.GANZ[t][1]: return texte17.GANZ[t][1]
    return woerter[t]
liste = {}
for t in woerter: liste.setdefault(umb.get(t, t), englisch(t))
liste.update(ZUSATZ)
m = re.match(r'const EN=new Map\(LANG==="en"\?Object\.entries\(\{', mitte); i = mitte.index("})", m.end()) if m else -1; assert m
rest = mitte[max(x.end() for x in re.finditer(r'"(?:[^"\\]|\\.)*":"(?:[^"\\]|\\.)*"', mitte)):]
s = kopf + m.group(0) + ",".join(J(a) + ":" + J(b) for a, b in liste.items()) + rest + ende
# Übrige Stellen mit Namen anderer Messenger dürfen nicht vorkommen
sicht = re.sub(r"base64,[A-Za-z0-9+/=]+", "", s)
assert not re.search(r"WhatsApp|Threema|Telegram|TeleGuard|\bSignal\b", sicht), re.findall(r".{40}(?:WhatsApp|Threema|Telegram|TeleGuard|\bSignal\b).{40}", sicht)[:3]

# 8. Aussehen, Code, Version, Prüfsummen
V = ":is(#_a#_b#_c#_d#_e#_f#_g#_h#_i#_j#_k#_l,html)"
regeln = [",".join(V + " " + x.strip() for x in sel.split(",")) + "{" + ";".join(d.strip() + "!important" for d in body.split(";") if d.strip()) + "}"
          for sel, body in re.findall(r"([^{}]*)\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", lies("app17.css"), flags=re.S))]
i = s.rindex("</style>", 0, s.index("<body")); s = s[:i] + "/* ---------- Version 1.7 ---------- */\n" + "\n".join(regeln) + "\n" + s[i:]
# In der App heißt es jetzt „Support“: Niemand darf sich so nennen, auch nicht als „Offizieller Support“ oder „Support-Team“
once('return p==="support"||RESERVED.some(r=>p.includes(r))};', 'return /^support|support$|(team|offiziell|official|hilfe|help|techni|kunden|customer|admin).*support|support.*(team|offiziell|official|hilfe|help|techni|kunden|customer|admin)/.test(p)||RESERVED.some(r=>p.includes(r))};')
# 8b. Zweiter Teil: Kontakt löschen, Anfrage ablehnen, gelöschte IDs, Gruppen, Auswahl, Chat-Schloss, Kontakt auf Zeit, Höchster Schutz
js2 = lies("app17b.js")
once('<symbol id="i-check"', '<symbol id="i-liste" viewBox="0 0 24 24"><path d="M3 7l2 2 3-4M3 17l2 2 3-4M12 7h9M12 17h9"/></symbol><symbol id="i-check"')
z12 = lambda i, ico, t: f'<button type="button" class="z12" id="{i}">{I(ico)}<span>{t}</span><b id="{i}s">Aus</b><svg class="ic nx" aria-hidden="true"><use href="#i-next"/></svg></button>'
i = s.index('<label class="z12" id="ttlrow">'); j = s.index("</label>", i) + 8; s = s[:j] + z12("kz17", "user", "Kontakt auf Zeit") + z12("cs17", "lock", "Chat sperren") + s[j:]
i = s.index('<button id="blockrep"'); j = s.index("</button>", i) + 9; s = s[:j] + f'<button id="kweg17" type="button" class="z12 rot"><i class="zi">{I("trash")}</i><span>Kontakt löschen</span></button>' + s[j:]
once('<div><button id="reqblock" type="button">Blockieren</button><button id="reqok" type="button">Annehmen</button></div></div>',
     '<button id="reqok" type="button">Annehmen</button><div><button id="reqno" type="button">Ablehnen</button><button id="reqblock" type="button">Blockieren</button></div></div>\n'
     '<div id="fortbar" hidden><div><span class="avatar" id="fortav" aria-hidden="true"></span><span><b class="tt14">Diese ID gibt es nicht mehr</b><small id="forttext"></small></span></div><button id="fortgo" type="button">Kontakt löschen</button></div>')
once('<button id="mstat" type="button" class="mrow">', f'<button id="mehr17" type="button"><i class="mt13">{I("liste")}</i><span>Mehrere auswählen</span></button><button id="mstat" type="button" class="mrow">')
once('<div id="unten">', '<div id="wahl17k" hidden><button type="button" id="wahl17x">Abbrechen</button><b id="wahl17n" role="status"></b><button type="button" id="wahl17a">Alle</button></div><div id="wahl17u" hidden><button type="button" id="wahl17w">Weiterleiten</button><button type="button" id="wahl17l">Löschen</button></div>\n<div id="unten">')
i = s.index('<button id="archrow"'); s = s[:i] + f'<button id="lockrow" type="button" hidden>{I("lock")}<span></span><em></em></button>' + s[i:]
i = s.index('<h2>App-Sperre</h2>'); s = s[:i] + '<div class="group">' + nav("hs17", "lock", "Höchster Schutz", "hs17s") + '</div>\n' + s[i:]
i = s.index('<button class="row nav" type="button" id="pwgo">'); s = s[:i] + nav("cl17", "chat", "Gesperrte Chats", "cl17s") + "\n" + s[i:]
# Gelöschte Kontakte tauchen in keiner Liste mehr auf
KO = "Object.keys(me.contacts||{}).filter(id=>!(me.blocked||{})[id]"; s = s.replace(KO + ")", "konten17().filter(id=>!(me.blocked||{})[id])").replace(KO + "&&!isSup(id))", "konten17().filter(id=>!(me.blocked||{})[id]&&!isSup(id))")
once("const all=Object.keys(me.contacts),active=", "const all=konten17(),active=")
once("...Object.keys(me.contacts)])].filter(x=>x!==me.id)", "...konten17()])].filter(x=>x!==me.id)")
once('$("contactcount").textContent=Object.keys(me.contacts).length', '$("contactcount").textContent=konten17().length')
once("const ids=Object.keys(me.contacts).filter(id=>id!==c.id&&", "const ids=konten17().filter(id=>id!==c.id&&")
once("const l=Object.keys(me.contacts).filter(id=>gut16(id)", "const l=konten17().filter(id=>gut16(id)")
once("...Object.keys(me.contacts||{}).filter(id=>(me.chats||{})[id]&&!(me.blocked||{})[id])],rows=[];", "...konten17().filter(id=>(me.chats||{})[id]&&!(me.blocked||{})[id])].filter(k=>!clAn17(k)),rows=[];")
once("const ids=Object.keys(me.contacts).filter(id=>!(me.blocked||{})[id]&&!(me.pending||{})[id]);if(!ids.length)return;", "const ids=konten17().filter(id=>!(me.blocked||{})[id]&&!(me.pending||{})[id]&&!fort17(id));if(!ids.length)return;")
once("x&&x.star&&(", "x&&x.star&&!clAn17(x.chat)&&!rest17(x.chat)&&(")
# Gesperrte Chats stehen nicht in der Liste
once("const every=[...groups,...active],stored=every.filter(isArch);", 'if(homeF==="lock"&&!clKeys17().length)homeF="all";const lk=homeF==="lock",every=lk?clKeys17():[...groups,...active].filter(k=>!clAn17(k)),stored=lk?[]:every.filter(isArch);')
once('$("segs").hidden=inArch;', '$("segs").hidden=inArch||lk;clZeile17(q);')
once("hit(k,q)&&(inArch?isArch(k):!!q||!isArch(k))&&(inArch||", "hit(k,q)&&(lk||inArch?!inArch||isArch(k):!!q||!isArch(k))&&(lk||inArch||")
once('$("nohits").hidden=!(groups.length+active.length)||keys.length>0;', '$("nohits").hidden=!(groups.length+active.length)||keys.length>0||!q&&!every.length;')
once("!inArch&&stored.length===every.length?", "!inArch&&stored.length&&stored.length===every.length?")
once('const fail=e=>{', 'const fail=e=>{if(e&&e.still)return;')
# Gelöschte IDs erkennen und überspringen
once('if(!found)throw new Error(_T("Diese ID gibt es nicht."));', 'if(!found)throw Object.assign(new Error(_T("Diese ID gibt es nicht.")),{nix:1});')
once("const peers=await Promise.all((group?group.members.filter(x=>x!==me.id):[target]).map(pair));", "const peers=group?await peers17(group):[await pair(target)];")
once("  await put(peer.sid,env);\n", "  try{await put(peer.sid,env)}catch(e){throw await fortPruef(peer,e)}\n")
once('if(!r)throw new Error(peer.id+_T(" muss zuerst die neue Version der App öffnen."));', 'if(!r)throw await fortPruef(peer,new Error(peer.id+_T(" muss zuerst die neue Version der App öffnen.")),1);')
once('if(!r)throw new Error(id+_T(" muss zuerst die neue Version der App öffnen."));', 'if(!r)throw await fortPruef({id,sid},new Error(id+_T(" muss zuerst die neue Version der App öffnen.")),1);')
once("{u:rec.u,s:rec.at,on})}catch(e){err=e}}", "{u:rec.u,s:rec.at,on})}catch(e){if(c.gid&&e&&e.fort)c.peers=c.peers.filter(p=>p!==peer);else err=e}}")
once("  for(const id of targets)if(id!==me.id)await send(await pair(id),plain);", "  await anAlle17(targets,plain);")
once("    for(const id of g.members)if(id!==me.id)await send(await pair(id),plain);", "    await anAlle17(g.members,plain);")
once("((me.groups[c.gid]||{}).members||[]).filter(x=>x!==me.id):[c.id];", "((me.groups[c.gid]||{}).members||[]).filter(x=>x!==me.id&&!fort17(x)):[c.id];")
once("ps=g?g.members.filter(x=>x!==me.id):[key],st=", "ps=g?g.members.filter(x=>x!==me.id&&!fort17(x)):[key],st=")
once('w:i===0?_T("Ersteller"):isAdm(g,id)?_T("Admin"):""})));', 'w:fort17(id)?_T("ID gelöscht"):i===0?_T("Ersteller"):isAdm(g,id)?_T("Admin"):""})));')
once('if((me.firstIn||{})[f]||r.text.startsWith(PHOTO)', 'if((me.firstIn||{})[f]&&!wieder17(f)||r.text.startsWith(PHOTO)')
# Gruppen: Name änderbar, Verlauf verschwindet beim Verlassen wirklich
once("m:me.groups[gid].members,mid,", "m:me.groups[gid].members,mid,...(me.groups[gid].nv?{nv:me.groups[gid].nv}:{}),")
once("  if(!known){\n    // Fremde", "  const nv=Number.isInteger(g.nv)&&g.nv>0&&g.nv<1e6&&safeName(g.n)?g.nv:0;\n  if(!known){\n    // Fremde")
once('{name:safeName(g.n)||_T("Gruppe"),members,', '{name:safeName(g.n)||_T("Gruppe"),members,...(nv?{nv}:{}),')
once("me.groups={...me.groups,[g.g]:{...known,members,a:(chief&&w?", "me.groups={...me.groups,[g.g]:{...known,...(nv>(known.nv||0)?{name:safeName(g.n),nv}:{}),members,a:(chief&&w?")
once("Mitglieder geändert|Admins geändert|", "Mitglieder geändert|Admins geändert|Gruppenname geändert|")
once('"Admins geändert":"Admins changed",', '"Admins geändert":"Admins changed","Gruppenname geändert":"Group name changed",')
once("function removeGroup(gid){delete me.groups[gid];delete (me.unread||{})[gid];delete previews[gid];save()}", "function removeGroup(gid){gruppeWeg17(gid)}")
once('_T("“ mehr. Zurück kommst du nur, wenn dich jemand neu hinzufügt.")', '_T("“ mehr. Der Verlauf wird auf deinem Gerät gelöscht. Zurück kommst du nur, wenn dich jemand neu hinzufügt.")')
once("const rows=await tx(\"msgs\",\"readonly\",o=>o.getAll()),next={};\n  for(const r of rows){const x=await unseal(r).catch(()=>null);if(x&&", "const rows=await tx(\"msgs\",\"readonly\",o=>o.getAll()),next={},alt=[];\n  for(const r of rows){const x=await unseal(r).catch(()=>null);if(x&&rest17(x.chat)){alt.push(x.mid);continue}if(x&&")
once("  lastInfo=next;\n", "  lastInfo=next;if(alt.length)await delMsgs(alt).catch(()=>{});\n")
once('"hrFrom","nkAsk","nkWatch","nkAllTo","kal"])', '"hrFrom","nkAsk","nkWatch","nkAllTo","kal","weg","kzeit","wieder","fort","pending","muted","mentioned"])')
once("me.chats={...me.chats,[id]:false};delete lastInfo[id];\n", "me.chats={...me.chats,[id]:false};delete lastInfo[id];clWeg17(id);\n")
js = lies("app17.js")+js2
once("// Startbild ausblenden, sobald die App steht\n", js + "// Startbild ausblenden, sobald die App steht\n")
s, n = re.subn(r"([Vv]ersion) 1\.6(?!:| -{5}|\.|[,)])", r"\1 1.7", s); print("Version", n)
s = s.replace(_a := "Dein Kontakt braucht mindestens Version 1.7", _a.replace("1.7", "1.6")).replace("Deine Kontakte brauchen mindestens Version 1.7", "Deine Kontakte brauchen mindestens Version 1.6")
once('id="version" data-build="12"', 'id="version" data-build="13"')
fehlt = sorted({t for t in re.findall(r'_T\("((?:[^"\\]|\\.)*)"\)', s) if json.loads('"' + t + '"') not in liste} - {"Build ", "Deutsch", "English", "Lena", "One Message Secret", "Pause", "🎬 Video"}); assert not fehlt, fehlt
body = s[s.index("<body"):s.index("<script>", s.index("<body"))]
ids = re.findall(r'\sid="([^"]+)"', body); assert len(ids) == len(set(ids)), "doppelte Kennung"
for n in set(re.findall(r'(?:icon|zeile14|schalt17)\("([a-z0-9]+)"', js)): assert f'id="i-{n}"' in s, "Zeichen fehlt: " + n
blocks = re.findall(r"<script>(.*?)</script>", s, re.S); assert len(blocks) == 6
h = " ".join("'sha256-" + base64.b64encode(hashlib.sha256(b.encode()).digest()).decode() + "'" for b in blocks)
s, n = re.subn(r"script-src (?:'sha256-[A-Za-z0-9+/=]+' ?)+'wasm-unsafe-eval';", f"script-src {h} 'wasm-unsafe-eval';", s); assert n == 1
open(out, "w", encoding="utf-8").write(s)
print("index.html", hashlib.sha256(s.encode()).hexdigest(), len(s))
