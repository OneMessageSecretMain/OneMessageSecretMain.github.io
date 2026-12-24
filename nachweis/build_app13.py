#!/usr/bin/env python3
"""Version 1.3 auf Basis der 1.2-Ausgabe: Feinschliff und leichter bedienbare Einstellungen.
Suche in den Einstellungen, Zurück-Knopf und Titel in einer Zeile, neue Ordnung der Zeilen, Farbe/Design/Schrift
direkt antippen, ein Knopf in der Schreibleiste. Behoben: PIN und Rechner ließen sich nicht einrichten.
Aufruf: build_app13.py <index.html aus build_app12> <ausgabe/index.html>"""
import base64, hashlib, json, os, re, sys
src, out = sys.argv[1:3]
D = os.path.dirname(os.path.abspath(__file__))
s = open(src, encoding="utf-8").read()
def once(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:100]); s = s.replace(old, new)
def ic(n): return f'<svg class="ic" aria-hidden="true"><use href="#i-{n}"/></svg>'
def nimm(a, z):
    """Schneidet a bis z (mit z) heraus und gibt es zurück."""
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); i = s.index(a); j = s.index(z, i) + len(z); t = s[i:j]; s = s[:i] + s[j:]; return t

# ---------------------------------------------------------------- 1. Aussehen
def teile(t, z=","):
    r, d, a = [], 0, ""
    for ch in t:
        if ch in "([": d += 1
        if ch in ")]": d -= 1
        if ch == z and not d: r.append(a); a = ""
        else: a += ch
    return r + [a]
V = ":is(#_a#_b#_c#_d#_e,html)"
css = re.sub(r"/\*.*?\*/", "", open(os.path.join(D, "app13.css"), encoding="utf-8").read(), flags=re.S)
regeln = []
for sel, body in re.findall(r"([^{}]*)\{([^{}]*)\}", css):
    neu = []
    for x in teile(sel.strip()):
        x = x.strip()
        for k, v in ((":DUNKEL", "html:not([data-theme=light])"), (":HELL", "html[data-theme=light]")):
            if x.startswith(k): x = v + x[len(k):]
        neu.append("html" + V + x[4:] if x.startswith("html") else V + " " + x)
    regeln.append(",".join(neu) + "{" + ";".join(d.strip() + "!important" for d in teile(body, ";") if d.strip()) + "}")
regeln.append("@keyframes zeig13{0%,55%{background-color:color-mix(in srgb,var(--accent) 24%,var(--card))}100%{background-color:transparent}}")
regeln.append("@keyframes auf13{from{opacity:0;transform:scale(.92) translateY(8px)}to{opacity:1;transform:none}}@media (prefers-reduced-motion:reduce){"+V+" :is(#reacts,.mgrp){animation:none!important}"+V+" #msgs .msg.lift{transition:none!important}}")
regeln.append(":is(#_a#_b#_c#_d#_e#_f,html) [hidden]{display:none!important}")
F = json.load(open(os.path.join(D, "schriften13.json"), encoding="utf-8"))["dateien"]
LAT = re.findall(r"font-family:Titel12;[^}]*?unicode-range:([^}]*)\}", s)[0]
regeln += [f"@font-face{{font-family:{n};font-weight:{w};font-display:block;src:url(data:font/woff2;base64,{F[k]}) format('woff2');unicode-range:{r}}}" for n, w, k, r in (("Code13", 680, "code-fett", LAT),)]
once("</style>", "/* ---------- Feinschliff (Version 1.3) ---------- */\n" + "\n".join(regeln) + "\n</style>")

# ---------------------------------------------------------------- 2. Fehler: zwei Felder hießen „q2“ (Kontakte-Suche und PIN wiederholen)
once('<input id="q2" type="password"', '<input id="qw2" type="password"')
once('$("q2").placeholder=_T("Nochmal eingeben")', '$("qw2").placeholder=_T("Nochmal eingeben")')
once('$("q1").inputMode=$("q2").inputMode=', '$("q1").inputMode=$("qw2").inputMode=')
once('c2=m==="pin"?$("q2").value.trim():norm($("q2").value)', 'c2=m==="pin"?$("qw2").value.trim():norm($("qw2").value)')

# ---------------------------------------------------------------- 3. Startseite der Einstellungen
def nav(anker): return nimm(anker, "</button>\n")
lock = nimm('<button id="locknow"', '</button>\n')
i = s.index('<div class="group">\n<button class="row nav c-green" type="button" data-open="security">'); z = s.index('<p class="foot">', i)
alt = s[i:z]
def zeile(a):
    k = alt.index(a); k = alt.rindex("<button", 0, k + 1); return alt[k:alt.index("</button>", k) + 9] + "\n"
R = {k: zeile(a) for k, a in dict(sec='data-open="security"', lang='id="langrow"', notify='data-open="notify"', chats='data-open="chats"', stars='data-open="stars"', look='data-open="look"', data='data-open="data"', disc='data-open="discover"', sup='id="support"', about='data-open="about"').items()}
R["stars"] = R["stars"].replace("<small>Nachrichten, die du dir gemerkt hast</small>", "")
R["data"] = R["data"].replace("<small>Was auf diesem Gerät liegt</small>", "")
R["sup"] = R["sup"].replace("<small>Fragen, Fehler melden, Hilfe</small>", "").replace("Kundendienst", "Hilfe und Kundendienst")
R["about"] = R["about"].replace("Über One Message Secret<small>Version, Rechtliches, Datenschutz</small>", "Über die App<small>Version 1.3</small>")
s = s[:i] + "".join('<div class="group">\n' + "".join(R[k] for k in g) + "</div>\n" for g in (("sec", "notify", "chats", "look"), ("stars", "data", "lang"), ("disc", "sup", "about"))) + s[z:]
once('<h1 id="seth1">Einstellungen</h1>', '<div id="sethead" class="hhead"><h1 id="seth1">Einstellungen</h1><button id="locknow" type="button" aria-label="Jetzt sperren">' + ic("lock") + '</button></div>\n<label class="search" id="setsuche">' + ic("search") + '<input id="qs" type="search" placeholder="Einstellungen durchsuchen" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="search"></label>\n<div class="group" id="sethits" hidden></div><p id="setnix" hidden>Nichts gefunden.</p>')
once('$("subsecurity").textContent=(q==="pin"?"PIN":q==="calc"?_T("Rechner-Tarnung"):_T("Passwort"))+" · "+(setting("blockUnknown")?_T("Nur für Kontakte"):_T("Für alle erreichbar"));', '$("subsecurity").textContent=q==="pin"?"PIN":q==="calc"?_T("Rechner-Tarnung"):_T("Passwort");')
once('$("subnotify").textContent=(me.push?_T("Benachrichtigungen an"):_T("Benachrichtigungen aus"))+(setting("quiet")!=="off"?_T(" · Ruhezeit"):"");', '$("subnotify").textContent=me.push?_T("An"):_T("Aus");')
once('$("subchats").textContent=_T("Selbstlöschen: ")+(String(setting("defTtl"))==="0"?_T("aus"):optText("defTtl",setting("defTtl")));', '$("subchats").textContent=String(setting("defTtl"))==="0"?"":_T("Selbstlöschen: ")+optText("defTtl",setting("defTtl"));')
once('$("sublook").textContent=optText("theme",setting("theme"))+" · "+optText("accent",setting("accent"))+" · "+optText("font",setting("font"));', '$("sublook").textContent=optText("theme",setting("theme"));')
once('$("discards").textContent=n===DISC.length?_T("7 Dinge zum Ausprobieren"):n?_T("Noch ")+n+_T(" zum Ausprobieren"):_T("Alles angesehen");', '$("discards").textContent=n?n+_T(" neu"):"";')

# ---------------------------------------------------------------- 4. Unterseiten: Kopf und „i“
once('const t=document.createElement("span");t.className="navt";t.textContent=h.textContent;t.setAttribute("aria-hidden","true");\n    up.before(bar);bar.append(up,t);', 'up.setAttribute("aria-label",_T("Zurück zu: ")+up.textContent.trim());up.before(bar);bar.append(up,h);')
once('    if("IntersectionObserver" in window)new IntersectionObserver(([e])=>bar.classList.toggle("solid",!e.isIntersecting&&!page.hidden),{rootMargin:"-56px 0px 0px 0px"}).observe(page.dataset.page==="account"?$("mename"):h);\n', '    addEventListener("scroll",()=>{if(!page.hidden)bar.classList.toggle("solid",scrollY>4)},{passive:true});\n')
once('sp.append(m);sp.after(b);', 'sp.append(b,m);')
once('<h1>Über One Message Secret</h1>', '<h1>Über die App</h1>')

# ---------------------------------------------------------------- 5. Zeilen neu ordnen
def row(k, attr="data-sel"):
    i = s.index(f'{attr}="{k}"', s.index('data-tab="settings"')); a = s.rindex('<label class="row"', 0, i); return s[a:s.index("</label>", i) + 8] + "\n"
def ersetze_gruppe(seite, neu):
    """Ersetzt den ersten <div class="group"> der Seite."""
    global s
    p = s.index(f'<div data-page="{seite}"'); a = s.index('<div class="group">', p); z = s.index("</div>\n", a) + 7
    alt = set(re.findall(r'data-(?:sel|set)="(\w+)"|id="(push)"', s[a:z])); assert alt == set(re.findall(r'data-(?:sel|set)="(\w+)"|id="(push)"', neu)), (seite, alt)
    s = s[:a] + neu + s[z:]
def G(titel, *zeilen): return (f"<h2>{titel}</h2>" if titel else "") + '<div class="group">\n' + "".join(zeilen) + "</div>\n"
S = lambda k: row(k, "data-set")
test = nimm('<h2>Klappt es nicht?</h2>\n<div class="group">', '</button></div>\n'); tb = test[test.index("<button"):test.index("</button>") + 9] + "\n"
tb = tb.replace("<small>Prüft Schritt für Schritt und schickt eine Probe.</small>", "").replace("Benachrichtigungen testen", "Testen, ob es klappt")
diag = nimm('<div class="group pad" id="pushdiagbox"', '</div>\n')
ersetze_gruppe("notify", G("", row("push", "id"), "@TEST@") + "@DIAG@" + G("Wenn die App offen ist", S("sound"), row("tone").replace("<span>Ton</span>", "<span>Klang</span>"), S("vibrate"), row("quiet")))
once("@TEST@", tb); once("@DIAG@", diag)
ersetze_gruppe("chats", G("Löschen", row("defTtl"), row("keepDays")) + G("Schreiben", S("enterSend"), S("noSuggest").replace("Tastatur-Vorschläge aus", "Ohne Wortvorschläge")) + G("Fotos und Sprache", row("photoSize"), S("disguise")) + G("Chatliste", row("sortChats")))
ersetze_gruppe("look", G("", row("theme"), row("accent"), row("font")) + G("Im Chat", row("wall"), row("bubble")) + G("Listen", S("showPics"), S("colorAvatars"), S("compact")) + G("Bewegung", S("calm")))
for a, b in (("<span>Lesebestätigungen senden<", "<span>Lesebestätigungen<"), ("<span>„Schreibt gerade“ zeigen<", "<span>„Schreibt gerade“<"), ("<span>Vorschau in der Chatliste<", "<span>Vorschau in der Liste<"), ("<span>Zufällige Sendeverzögerung<", "<span>Zufällig verzögern<"), ("<span>Beim Wechsel verdecken<", "<span>Inhalt verdecken<"), ("<span>Löschen, wenn unbenutzt<", "<span>Ungenutzt löschen<")): once(a, b)

# Sicherheit: Notfall vor „Mehr“, jede Zeile mit Symbol
notfall = nimm('<h2>Für den Notfall</h2>', 'Jetzt alles auf diesem Handy löschen</span></button></div>')
notfall = notfall.replace('<summary><span>Notfall-Code', f'<summary><i class="ai ">{ic("key")}</i><span>Notfall-Code').replace('class="row nav" id="panicnow"><span class="dzt">', f'class="row nav rot13" id="panicnow"><i class="ai red">{ic("trash")}</i><span class="dzt">')
assert notfall.count('class="ai') == 2
k = s.index('<h2>Mehr</h2>', s.index('<div data-page="security"')); s = s[:k] + notfall + "\n" + s[k:]
i = s.index('data-open="konto"', s.index('<div data-page="security"')); a = s.rindex("<button", 0, i); z = s.index("</button>", i) + 9
s = s[:a] + f'<button class="row nav" type="button" id="pwgo"><i class="tile t-gray">{ic("key")}</i><span>Passwort ändern</span>{ic("next")}</button>' + s[z:]
once('<summary><span>ID sichern', f'<summary><i class="ai ">{ic("save")}</i><span>ID sichern'); once('<summary><span>Auf neues Handy umziehen', f'<summary><i class="ai ">{ic("phone")}</i><span>Auf neues Handy umziehen')
once('tone:["mic","t-teal"]', 'tone:["play","t-teal"]')


# ---------------------------------------------------------------- 5b. Nachrichten-Menü
i = s.index('<div class="group mgrp"><button id="retrybtn"'); z = s.index('<div id="msub" hidden>', i); alt = s[i:z]
assert re.findall(r'id="(\w+)"', alt) == ["retrybtn", "replybtn", "editbtn", "fwdbtn", "starbtn", "copymsg", "mstat", "mstatv", "menc", "mencv", "mcode", "mcodev", "delme", "delall"]
kn = lambda i, t, n: f'<button id="{i}" type="button"><i class="mk13">{ic(n)}</i><span>{t}</span></button>'
ze = lambda i, t, n, m="", c="", v=False: f'<button id="{i}" type="button"{" class=" + chr(34) + c + chr(34) if c else ""}{" hidden" if v else ""}><i class="mt13">{ic(n)}</i><span>{t}</span>{m}</button>'
ch = '<svg class="ic chev" aria-hidden="true"><use href="#i-next"/></svg>'
s = s[:i] + '<div class="group mgrp mq13">' + kn("replybtn", "Antworten", "reply") + kn("copymsg", "Kopieren", "copy") + kn("fwdbtn", "Weiterleiten", "send2") + kn("starbtn", "Merken", "star") + '</div>\n<div class="group mgrp mz13">' \
  + ze("retrybtn", "Erneut senden", "send", v=True) + ze("editbtn", "Bearbeiten", "pen", v=True) + ze("mstat", "Status", "check", '<b id="mstatv"></b>' + ch, "mrow") + ze("menc", "Verschlüsselung", "lock", '<b id="mencv">Ende-zu-Ende</b>' + ch, "mrow") + ze("mcode", "Sicherheitscode", "shield", '<b id="mcodev"></b>' + ch, "mrow") \
  + '</div>\n<div class="group mgrp mz13">' + ze("delme", "Nur bei mir löschen", "trash", c="dz") + ze("delall", "Für alle löschen", "trash", c="dz") + '</div>\n</div>\n' + s[z:]
i = s.index("function ctxPlace(){"); z = s.index("function ctxOn(el){", i); s = s[:i] + s[z:]
once('const closeSheet=()=>{if(selected)selected.classList.remove("lift");selected=null;', 'const closeSheet=()=>{if(selected){selected.classList.remove("lift");selected.style.removeProperty("--hoch13");selected.style.clipPath=""}ort13=null;selected=null;')
once('addEventListener("resize",()=>{if(selected)ctxPlace()});', 'addEventListener("resize",()=>{if(selected)ctxPlace(true)});')
once('mmFill(rec).then(ctxPlace)', 'mmFill(rec).then(()=>ctxPlace())'); once('requestAnimationFrame(ctxPlace);', 'ctxPlace(true);')
once('$("starbtn").querySelector("span").textContent=el.rec.star?_T("Nicht mehr merken"):_T("Merken");', '$("starbtn").querySelector("span").textContent=el.rec.star?_T("Gemerkt"):_T("Merken");$("starbtn").classList.toggle("an",!!el.rec.star);$("starbtn").setAttribute("aria-pressed",String(!!el.rec.star));')
once('if(!el)return;const x=e.clientX-sx,y=e.clientY-sy;\n    if(!on){if(Math.abs(y)>12&&', 'if(!el||selected)return;const x=e.clientX-sx,y=e.clientY-sy;\n    if(!on){if(Math.abs(y)>12&&')
once('_T("Eigener Schlüssel für diese Nachricht")', '_T("Eigener Schlüssel")')

# ---------------------------------------------------------------- 6. Texte
once('_T(". Eine Fachfirma prüft später.")', '_T(". Noch nicht von einer Fachfirma geprüft.")')
T = {"Einstellungen durchsuchen": "Search settings", "Hilfe und Kundendienst": "Help and support", "Über die App": "About the app", "Version 1.3": "Version 1.3", "Zurück zu: ": "Back to: ", " neu": " new",
 "Wenn die App offen ist": "While the app is open", "Testen, ob es klappt": "Test if it works", "Klang": "Sound", "Löschen": "Delete", "Schreiben": "Writing", "Fotos und Sprache": "Photos and voice", "Chatliste": "Chat list",
 "Im Chat": "In the chat", "Listen": "Lists", "Bewegung": "Motion", "Ohne Wortvorschläge": "No word suggestions", "Lesebestätigungen": "Read receipts", "„Schreibt gerade“": "“Typing”", "Vorschau in der Liste": "Preview in the list", "Zufällig verzögern": "Random delay", "Inhalt verdecken": "Hide content", "Eigener Schlüssel": "Own key", "Gemerkt": "Saved", "Ungenutzt löschen": "Delete when unused",
 "Auto": "Auto", "Hell": "Light", "Dunkel": "Dark", "Schwarz": "Black", "An": "On", "Aus": "Off", "Jetzt sperren": "Lock now", "Profilbild ändern": "Change profile picture", "Name und Info ändern": "Change name and info",
 ". Noch nicht von einer Fachfirma geprüft.": ". Not yet audited by a professional firm."}
m = re.search(r'"Falsche PIN\.":"[^"]*",', s); assert m
J = lambda x: json.dumps(x, ensure_ascii=False)
en = s[s.index('const EN=new Map('):]; en = en[:en.index("\n")]
s = s[:m.end()] + "".join(J(a) + ":" + J(b) + "," for a, b in T.items() if J(a) + ":" not in en) + s[m.end():]

# ---------------------------------------------------------------- 7. Neuer Code
once('// Startbild ausblenden, sobald die App steht\n', open(os.path.join(D, "app13.js"), encoding="utf-8").read() + '// Startbild ausblenden, sobald die App steht\n')
ids = re.findall(r'\sid="([^"]+)"', s[s.index("<body"):s.index("<script>", s.index("<body"))]); assert len(ids) == len(set(ids)), "doppelte Kennung"
blocks = re.findall(r"<script>(.*?)</script>", s, re.S); assert len(blocks) == 6
hashes = " ".join("'sha256-" + base64.b64encode(hashlib.sha256(b.encode()).digest()).decode() + "'" for b in blocks)
s, n = re.subn(r"script-src (?:'sha256-[A-Za-z0-9+/=]+' ?)+'wasm-unsafe-eval';", f"script-src {hashes} 'wasm-unsafe-eval';", s); assert n == 1
open(out, "w", encoding="utf-8").write(s)
print("index.html", hashlib.sha256(s.encode()).hexdigest(), len(s))
