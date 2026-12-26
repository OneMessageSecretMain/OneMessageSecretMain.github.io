#!/usr/bin/env python3
"""Version 1.5.1 auf Basis der 1.5-Ausgabe: Melden für Personen, Gruppen und einzelne Nachrichten auf einer Seite,
Nutzungsregeln und Datenschutz schon auf der Startseite lesbar, Regeln neu, keine Bezeichnung „Testversion“ mehr.
Verschlüsselung, Server und sw.js bleiben unverändert.
Aufruf: build_app151.py <index.html aus build_app15> <ausgabe/index.html>"""
import base64, hashlib, json, os, re, sys
src, out = sys.argv[1:3]
D = os.path.dirname(os.path.abspath(__file__))
s = open(src, encoding="utf-8").read()
lies = lambda n: open(os.path.join(D, n), encoding="utf-8").read()
def once(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (c, old[:110]); s = s.replace(old, new)
def weg(von, bis):
    """Entfernt alles von „von“ bis vor „bis“."""
    global s
    assert s.count(von) == 1, von[:80]; a = s.index(von); b = s.index(bis, a); s = s[:a] + s[b:]
I = lambda n: f'<svg class="ic" aria-hidden="true"><use href="#i-{n}"/></svg>'
J = lambda x: json.dumps(x, ensure_ascii=False)

# 1. Startseite und Texte
once('akzeptierst du die Nutzungsregeln: keine illegalen Inhalte, keine Belästigung, kein Spam. Jede ID kann gemeldet und blockiert werden.</p>',
     'akzeptierst du die <button type="button" class="ln151" data-recht="2">Nutzungsregeln</button> und bestätigst, dass du mindestens 16 bist. Wie wir mit Daten umgehen, steht im <button type="button" class="ln151" data-recht="1">Datenschutz</button>.</p>')
once('<span>Testversion 1.5</span>', '<span>Version 1.5</span>')
once('[_T("Testversion"),_T("Noch keine Fachfirma', '[_T("Prüfung steht aus"),_T("Noch keine Fachfirma')
once('_T("Testversion für Freunde. Die Angaben zum Anbieter werden vor der Veröffentlichung ergänzt.")', '_T("Die Angaben zum Anbieter fehlen noch.")')
a = s.index('<p>One Message Secret duldet keine illegalen'); b = s.index('<p>Datenschutz und Konto-Löschen gibt es auch als Webseite', a)
s = s[:a] + '''<p><b>Das ist verboten:</b> illegale Inhalte, Belästigung, Drohungen, Hass, Betrug, Spam und sexuelle Inhalte ohne Einverständnis.</p>
<p><b>Schutz von Kindern:</b> Darstellungen von sexuellem Missbrauch und jede Annäherung an Kinder sind verboten. Solche IDs sperren wir und melden sie den Behörden.</p>
<p><b>Melden und blockieren:</b> Du kannst Personen, Gruppen und einzelne Nachrichten melden. Wir sehen uns jede Meldung an und sperren IDs, die gegen die Regeln verstoßen.</p>
<p><b>Mindestalter:</b> 16 Jahre.</p>
<p><b>Keine Garantie:</b> Wir können nicht versprechen, dass die App immer erreichbar ist oder jede Nachricht ankommt.</p>
''' + s[b:]
# Datenschutz: Was bei einer Meldung mitgeht. Deutsch auf der Seite und in der Wörterliste, dazu die Übersetzung
once('die du selbst abschickst (Fehler oder gemeldete Nutzer).', 'die du selbst abschickst: der Grund, dein Text, wen du meldest, bei Gruppen auch Name und Kennung der Gruppe, und Nachrichten nur, wenn du sie mitschickst.', 2)
once('reports that you send yourself (bugs or reported users).', 'reports that you send yourself: the reason, your text, who you report, for groups also the name and identifier of the group, and messages only if you include them.')
once('_T("Der Dienst „notify“ auf dem Server ist veraltet. Ersetze ihn durch notify.ts aus Version 32 und führe version32.sql aus.")', '_T("Der Dienst für Benachrichtigungen antwortet gerade nicht. Versuch es später noch einmal.")')

# 2. Alte Melde-Box weg, neue Wege hinein
weg('<div id="abuse" class="group pad" hidden>', '<p id="infonote">')
once('<button id="reportuser" type="button"><span>Melden</span></button>', '')
once('$("chatempty").hidden=true;$("abuse").hidden=true;', '$("chatempty").hidden=true;')
once('$("reportuser").hidden=!!group;', '')
weg('// ---------- Nutzer melden ----------\n', '// ---------- Benachrichtigungen testen ----------')
once('[_T("Melden"),()=>$("reportuser").onclick()]', '[_T("Melden"),()=>melden151({id:c.id})]')
once('<button id="leave" type="button" class="z12 rot">', f'<button id="grep151" type="button" class="z12 rot" hidden><i class="zi">{I("flag")}</i><span>Gruppe melden</span></button><button id="leave" type="button" class="z12 rot">')
once('<span>Für alle löschen</span></button></div>\n</div>', f'<span>Für alle löschen</span></button><button id="mrep151" type="button" class="dz"><i class="mt13">{I("flag")}</i><span>Melden</span></button></div>\n</div>')
once('$("delall").hidden=!el.classList.contains("me");', '$("delall").hidden=!el.classList.contains("me");$("mrep151").hidden=!el.rec||!!el.rec.mine||!open||isSup(el.rec.peer||open.id);')
once('  fenster14(who(id),id,gruppe14(...a),...b);\n', '  if(!isSup(id))b.push(gruppe14(zeile14("flag",_T("Melden"),"",zu(()=>melden151({id})),{rot:true,ohne:true})));\n  fenster14(who(id),id,gruppe14(...a),...b);\n')
assert '$("abuse")' not in s and "reportuser" not in s and "evidence(" not in s

# 3. Aussehen
V = ":is(#_a#_b#_c#_d#_e#_f#_g#_h#_i#_j#_k,html) "
regeln = [",".join(V + x.strip() for x in sel.split(",")) + "{" + ";".join(d.strip() + "!important" for d in body.split(";") if d.strip()) + "}"
          for sel, body in re.findall(r"([^{}]*)\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", lies("app151.css"), flags=re.S))]
schalter = [z.replace("#fen14 label", ".me151 label") for z in s.split("\n") if "#fen14 label.z14" in z]; assert len(schalter) >= 6, len(schalter)
i = s.rindex("</style>", 0, s.index("<body")); s = s[:i] + "/* ---------- Version 1.5.1 ---------- */\n" + "\n".join(regeln + schalter) + "\n" + s[i:]
once("// Startbild ausblenden, sobald die App steht\n", lies("app151.js") + "// Startbild ausblenden, sobald die App steht\n")

# 4. Alte Texte aus der Wörterliste, neue hinein, Version und Prüfsummen
en = s[s.index("const EN=new Map("):]; en = en[:en.index("\n")]; neu = en
for t in ("Melden ist auf dem Server noch nicht eingerichtet (version32.sql fehlt).", "Der Dienst „notify“ auf dem Server ist veraltet. Ersetze ihn durch notify.ts aus Version 32 und führe version32.sql aus.",
          "Die App ist eine Testversion. Es gibt keine Garantie, dass sie immer funktioniert oder dass Nachrichten ankommen.", "Testversion", "Testversion 1.5",
          "Testversion für Freunde. Die Angaben zum Anbieter werden vor der Veröffentlichung ergänzt.", ". Eine Fachfirma prüft später."):
    neu, k = re.subn(re.escape(J(t)) + r':"(?:[^"\\]|\\.)*",', "", neu); assert k >= 1, t
m = re.search(r'"Falsche PIN\.":"[^"]*",', neu); assert m
T = json.loads(lies("englisch151.json"))
neu = neu[:m.end()] + "".join(J(a) + ":" + J(b) + "," for a, b in T.items() if J(a) + ":" not in neu) + neu[m.end():]
once(en, neu)
s, n = re.subn(r"([Vv]ersion) 1\.5(?![.\d])(?! -{5})(?!\))", r"\1 1.5.1", s); assert n == 8, n
once('id="version" data-build="10"', 'id="version" data-build="11"')
assert "Testversion" not in s and "version32" not in s
body = s[s.index("<body"):s.index("<script>", s.index("<body"))]
ids = re.findall(r'\sid="([^"]+)"', body); assert len(ids) == len(set(ids)), "doppelte Kennung"
blocks = re.findall(r"<script>(.*?)</script>", s, re.S); assert len(blocks) == 6
h = " ".join("'sha256-" + base64.b64encode(hashlib.sha256(b.encode()).digest()).decode() + "'" for b in blocks)
s, n = re.subn(r"script-src (?:'sha256-[A-Za-z0-9+/=]+' ?)+'wasm-unsafe-eval';", f"script-src {h} 'wasm-unsafe-eval';", s); assert n == 1
open(out, "w", encoding="utf-8").write(s)
print("index.html", hashlib.sha256(s.encode()).hexdigest(), len(s))
