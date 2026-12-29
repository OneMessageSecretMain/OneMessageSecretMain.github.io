#!/usr/bin/env python3
"""Prüfungen für 1.9: Umstieg von 1.7 (Passwort, PIN, Rechner, gemischt) und Ablenk-Passwort mit zweitem Bereich.
Aufruf: nachweis-n62.py <Ordner nachweis> <index.html 1.7> <index.html 1.9>"""
import os, re, sys, json, base64, hashlib
NW, ALT, NEU = [os.path.abspath(x) for x in sys.argv[1:4]]
sys.argv = ["x", os.path.dirname(NW)]
q = open(NW + "/app_nachweis.py", encoding="utf-8").read().split("with sync_playwright() as pw:")[0]
g = {"__file__": NW + "/app_nachweis.py", "__name__": "x"}; exec(compile(q, "kopf", "exec"), g)
ST, WEB, URL, PW, pruef, warte, db = (g[k] for k in ("ST", "WEB", "URL", "PW", "pruef", "warte", "db"))
def einlegen(datei):
    h = open(datei, encoding="utf-8").read(); r = re.search(r'const RELAY="([^"]+)";', h).group(1)
    h = h.replace(f'const RELAY="{r}";', f'const RELAY="{ST.RELAY}";', 1)
    h = re.sub(r'const GW_KID=\d+,GW_PKB=Uint8Array\.from\(atob\("[A-Za-z0-9_-]+"', f'const GW_KID={ST.pub["kid"]},GW_PKB=Uint8Array.from(atob("{ST.pub["x"]}"', h)
    h = h.replace(f"connect-src {r} 'self';", f"connect-src {ST.RELAY} 'self';", 1)
    bl = re.findall(r"<script>(.*?)</script>", h, re.S)
    h = re.sub(r"script-src (?:'sha256-[A-Za-z0-9+/=]+' ?)+'wasm-unsafe-eval';", "script-src " + " ".join("'sha256-" + base64.b64encode(hashlib.sha256(x.encode()).digest()).decode() + "'" for x in bl) + " 'wasm-unsafe-eval';", h, count=1)
    open(WEB + "/index.html", "w", encoding="utf-8").write(h)
ruhe = lambda: db("truncate public.rate_log") if db("select to_regclass('public.rate_log')")[0][0] else None
FE = []
def halt(p, js, sek=30):
    if not warte(p, js, sek): raise Exception('wartet vergeblich: ' + js + ' | ' + str(p.evaluate("$('error').textContent")))
def seite(b, name, ctx=None):
    if not ctx:
        ctx = b.new_context(viewport={"width": 390, "height": 844}, service_workers="block"); ctx.route(ST.RELAY + "/r/*", g["route_fuer"](name))
    p = ctx.new_page(); p.on("pageerror", lambda e: FE.append(f"{name}: {e}")); return ctx, p
def neu(p): p.goto(URL); halt(p, "!document.getElementById('lock').hidden||!document.getElementById('intro').hidden", 30); p.wait_for_timeout(250)
def auf(p, pw, geht=True):
    p.evaluate("$('error').textContent=''"); p.evaluate("lockView('pw')"); p.fill("#pin", pw); p.click("#unlock .main")
    if geht: return warte(p, "!!priv&&!$('home').hidden", 25)
    halt(p, "!document.querySelector('#unlock .main').disabled", 25); p.wait_for_timeout(200); return not p.evaluate("!!priv")
def pin(p, c):
    for z in c: p.locator("#pinkeys button", has_text=re.compile("^" + z + "$")).click()
    p.locator("#pinkeys button", has_text="✓").click()
def sperren(p): p.evaluate("lock()"); halt(p, "typeof me!=='undefined'&&me&&!priv&&!document.getElementById('lock').hidden", 15); p.wait_for_timeout(300)
def verbinden(A, B):
    """Gegenseitig verifiziert, ohne Umweg über die Oberfläche."""
    a, b = A.evaluate("me.id"), B.evaluate("me.id")
    for P in (A, B): halt(P, "me.fpv===2", 30)   # erst nach dem ersten Abruf, sonst räumt die App die Angaben wieder weg
    for P, i in ((A, b), (B, a)):
        for n in range(40):
            if P.evaluate("async i=>{try{if(!open||open.id!==i||!open.keys||!open.keys[i])await chat(i)}catch{}const k=open&&open.keys&&open.keys[i];if(!k)return false;me.verified={...me.verified,[i]:k.fp};me.vby={...me.vby,[i]:k.fp};save();gate();return true}", i): break
            P.wait_for_timeout(700)
        else: raise Exception("Schlüssel kam nicht")
        halt(P, "!!(me.verified||{})['%s']" % i, 5)
    return a, b
def schick(P, i, t): P.evaluate("async([i,t])=>{await chat(i);await post(open,t)}", [i, t]); P.wait_for_timeout(500)
HAT = "async t=>{const r=await tx('msgs','readonly',o=>o.getAll());for(const x of r){const y=await unseal(x).catch(()=>null);if(y&&y.text===t)return true}return false}"
def hat(P, t, sek=25):
    for _ in range(sek * 2):
        if P.evaluate(HAT, t): return True
        P.evaluate("poll()"); P.wait_for_timeout(500)
    return False
ZW = "Gurken-Tasse-77"; PIN1, PIN2 = "739105", "284619"
with g["sync_playwright"]() as pw:
    b = pw.chromium.launch()
    # ---------- N62 Umstieg ----------
    einlegen(ALT); P = {}
    for n in ("Passwort", "Pin", "Rechner", "Freund"):
        c, p = seite(b, n); g["anlegen"](p); P[n] = (c, p); ruhe()
    F = P["Freund"][1]; ids = {}
    for n in ("Passwort", "Pin", "Rechner"): ids[n] = verbinden(P[n][1], F); schick(P[n][1], ids[n][1], "alt-" + n); hat(F, "alt-" + n); schick(F, ids[n][0], "zurück-" + n); hat(P[n][1], "zurück-" + n)
    for n, m, c in (("Pin", "pin", PIN1), ("Rechner", "calc", "4711×38")):
        P[n][1].evaluate("async([m,c,w])=>{me.q=await makeQuick(m,c,await readKey(w));save();flushSave()}", [m, c, PW])
    pruef("N62.0", "Ausgangslage ist wirklich 1.7 mit PIN und Rechner", all(x[1].evaluate("$('version').textContent").strip() == "Version 1.7" for x in P.values()) and P["Rechner"][1].evaluate("me.q.mode") == "calc")
    for n in ("Passwort", "Pin", "Rechner"): P[n][1].evaluate("flushSave()")
    ruhe(); einlegen(NEU)
    for n in ("Passwort", "Pin", "Rechner"): neu(P[n][1])
    p = P["Passwort"][1]; ok = auf(p, PW); pruef("N62.1", "Umstieg 1.7 auf 1.9 mit Passwort: öffnet, Chats und ID bleiben", ok and p.evaluate("me.id") == ids["Passwort"][0] and hat(p, "alt-Passwort", 3) and hat(p, "zurück-Passwort", 3))
    p = P["Pin"][1]; pruef("N62.2a", "PIN-Feld erscheint nach dem Umstieg", p.is_visible("#pinpad")); pin(p, PIN1); ok = warte(p, "!!priv", 25); pruef("N62.2b", "Umstieg mit PIN: öffnet, Chats bleiben", ok and hat(p, "alt-Pin", 3))
    r = P["Rechner"][1]
    pruef("N62.3a", "Rechner-Nutzer sehen den normalen Sperrbildschirm mit Hinweis im Feld", r.is_visible("#unlock") and "Rechnung" in r.get_attribute("#pin", "placeholder") and r.locator("#calc").count() == 0)
    pruef("N62.3b", "Falsche Rechnung öffnet nicht", auf(r, "4711*39", False))
    pruef("N62.3c", "Die alte Rechnung öffnet weiter, auch mit Handy-Zeichen *", auf(r, "4711*38") and hat(r, "alt-Rechner", 3))
    r.wait_for_timeout(1300); pruef("N62.3d", "Danach erklärt ein Fenster den Wegfall und bietet eine PIN an", "Taschenrechner wurde entfernt" in r.inner_text("#fen14"))
    r.evaluate("fensterZu14()"); sperren(r); pruef("N62.3e", "Das Passwort öffnet auch bei Rechner-Nutzern", auf(r, PW))
    r.wait_for_timeout(1200); pruef("N62.3f", "Der Hinweis kommt nur einmal", not r.is_visible("#fen14"))
    sperren(r); pruef("N62.3g", "Die Rechnung geht auch beim zweiten Mal, mit = am Ende", auf(r, "4711 x 38="))
    r.evaluate("async([c,w])=>{tab('settings');page('security');$('qmode').value='pin';$('qmode').onchange();$('q1').value=c;$('qw2').value=c;$('qpw').value=w}", [PIN1, PW]); r.evaluate("$('qform').requestSubmit($('qform').querySelector('.main'))")
    warte(r, "me.q&&me.q.mode==='pin'"); sperren(r); ok = r.is_visible("#pinpad"); pin(r, PIN1); pruef("N62.3h", "Nach dem Wechsel auf PIN gilt die PIN, die Rechnung nicht mehr", ok and warte(r, "!!priv", 25)); sperren(r); pruef("N62.3i", "Rechnung nach PIN-Wahl ungültig", auf(r, "4711*38", False)); auf(r, PW)
    schick(p, ids["Pin"][1], "neu19"); pruef("N62.4", "1.9 und 1.7 schreiben sich gegenseitig", hat(F, "neu19")); schick(F, ids["Pin"][0], "von17"); pruef("N62.5", "Nachricht von 1.7 kommt in 1.9 an", hat(p, "von17"))
    # ---------- N63 Ablenk-Passwort ----------
    A = P["Passwort"][1]; ruhe(); neu(F); auf(F, PW)
    leer = A.evaluate("JSON.parse(localStorage.getItem(STORE)).zw")
    pruef("N63.1", "Auch ohne Ablenk-Passwort liegt ein gleich aufgebauter Bereich da, und es ist An/Aus nicht zu sehen", bool(leer) and A.evaluate("Object.keys(JSON.parse(localStorage.getItem(STORE))).some(k=>k.startsWith('zw')&&k!=='zw')") is False)
    def einrichten(p, alt, zw, zw2=None, pins=None):
        p.evaluate("()=>{seiteWeg14();home();tab('settings');page('notfall')}"); p.wait_for_timeout(500); p.click("#zw19"); p.wait_for_timeout(300)
        if p.is_visible("#zw1") is False and p.inner_text("#s14go") == "Einrichten": p.click("#s14go")
        p.fill("#zw0", alt); p.fill("#zw1", zw); p.fill("#zw2", zw2 or zw)
        if pins: p.fill("#zw3", pins); p.fill("#zw4", pins)
        p.click("#s14go"); halt(p, "!document.getElementById('s14go').disabled", 40); return p.inner_text("#error")
    e = [einrichten(A, "falsch-Falsch-1", ZW), einrichten(A, PW, "12345678"), einrichten(A, PW, ZW, ZW + "x"), einrichten(A, PW, PW)]
    pruef("N63.2", "Falsches Passwort, zu leichtes, ungleiches und gleiches Ablenk-Passwort werden abgelehnt", "aktuelles Passwort ist falsch" in e[0] and "zu leicht" in e[1] and "nicht gleich" in e[2] and "anders sein" in e[3], str(e))
    n0 = db("select count(*) from public.users")[0][0]; e = einrichten(A, PW, ZW); A.wait_for_timeout(300)
    pruef("N63.3", "Einrichten klappt und legt eine zweite ID an", "bereit" in A.inner_text("#s14in") and db("select count(*) from public.users")[0][0] == n0 + 1, e)
    voll = A.evaluate("JSON.parse(localStorage.getItem(STORE)).zw")
    form = lambda z: (sorted(z), sorted(z["vault"]), sorted(z["pz"]), len(z["vault"]["c"]), len(z["salt"]), len(z["iv"]), len(z["n"]))
    pruef("N63.4", "Echter und leerer zweiter Bereich haben gleichen Aufbau und gleiche Größe", form(leer) == form(voll) and abs(len(leer["locked"]) - len(voll["locked"])) <= 8, f"{form(leer)} {form(voll)} {len(leer['locked'])} {len(voll['locked'])}")
    ida = A.evaluate("me.id"); A.click("#s14go"); halt(A, "typeof me!=='undefined'&&me&&!priv&&!document.getElementById('lock').hidden", 30); A.wait_for_timeout(400)
    pruef("N63.5", "Ablenk-Passwort öffnet den zweiten Bereich: andere ID, keine Chats, keine Kontakte", auf(A, ZW) and A.evaluate("me.id") != ida and A.evaluate("Object.keys(me.contacts).length") == 0 and not A.evaluate(HAT, "alt-Passwort"))
    idz = A.evaluate("me.id"); sicht = A.evaluate("()=>{const t=[];for(const p of ['main','security','privacy','notfall','expert','schutz','notify','sichern','data','konto']){try{page(p)}catch{}t.push(document.body.innerText)}return t.join('\\n')+JSON.stringify(me)}")
    pruef("N63.6", "Im zweiten Bereich verrät nichts den Hauptbereich", ida not in sicht and ids["Passwort"][1] not in sicht and "Hauptbereich" not in sicht and A.inner_text("#zw19s") == "Aus")
    e = einrichten(A, ZW, "Lampe-Fisch-31"); pruef("N63.7", "Wer im zweiten Bereich ein Ablenk-Passwort einrichten will, bekommt nur eine neutrale Meldung, der Hauptbereich bleibt", "später erneut" in e, e)
    A.evaluate("()=>{seiteWeg14();home()}"); ids2 = verbinden(A, F); schick(A, ids2[1], "aus-zwei"); pruef("N63.8", "Schreiben aus dem zweiten Bereich klappt", hat(F, "aus-zwei")); schick(F, ids2[0], "an-zwei"); pruef("N63.9", "Empfangen im zweiten Bereich klappt", hat(A, "an-zwei"))
    schick(F, ida, "an-haupt-während-zwei"); A.wait_for_timeout(2500); pruef("N63.10", "Nachrichten an den Hauptbereich erscheinen im zweiten nicht", not A.evaluate(HAT, "an-haupt-während-zwei"))
    A.evaluate("me.testz='x';save();flushSave()"); sperren(A)
    w = [auf(A, PW), A.evaluate("me.id") == ida, hat(A, "alt-Passwort", 3), hat(A, "an-haupt-während-zwei"), not A.evaluate(HAT, "aus-zwei")]
    pruef("N63.11", "Das normale Passwort öffnet den Hauptbereich unverändert, samt wartender Nachricht", all(w), str(w) + A.inner_text("#error") + str(F.evaluate("i=>chatMsgs(i).then(l=>l.slice(-2).map(x=>JSON.stringify(x).slice(0,400)))", ida)))
    A.evaluate("me.testh='y';save();flushSave()"); sperren(A); ok = auf(A, ZW) and A.evaluate("me.testz") == "x" and hat(A, "aus-zwei", 3) and hat(A, "an-zwei", 3); sperren(A)
    pruef("N63.12", "Beide Bereiche behalten ihre Daten über mehrere Wechsel", ok and auf(A, PW) and A.evaluate("me.testh") == "y")
    A.evaluate("()=>{home();tab('settings');page('notfall')}"); A.wait_for_timeout(400); A.click("#zw19"); A.wait_for_timeout(300)
    pruef("N63.13", "Verwalten zeigt „An“ und wann er benutzt wurde", A.inner_text("#zw19s") == "An" and "Heute" in A.inner_text("#s14in"))
    sperren(A); f0 = A.evaluate("me.fails||0"); auf(A, "ganz-Falsch-9", False); f1 = A.evaluate("me.fails"); auf(A, ZW); sperren(A)
    pruef("N63.14", "Ein falsches Passwort zählt, und das Ablenk-Passwort setzt den Zähler nicht zurück", f1 == f0 + 1 and A.evaluate("me.fails") == f1)
    auf(A, PW)
    # zwei Fenster gleichzeitig
    _, A2 = seite(b, "Passwort", P["Passwort"][0]); neu(A2); auf(A2, ZW); A2.evaluate("me.fenster=1;save();flushSave()"); A.evaluate("me.fenster=2;save();flushSave()"); A2.evaluate("me.fenster=3;save();flushSave()"); A.evaluate("me.fensterb=4;save();flushSave()"); A2.close(); sperren(A); auf(A, ZW); z = A.evaluate("me.fenster"); sperren(A); auf(A, PW)
    pruef("N63.15", "Zwei offene Fenster überschreiben sich die Bereiche nicht", z == 3 and A.evaluate("[me.fenster,me.fensterb].join()") == "2,4", str(z))
    # Sicherung/Übertragung nimmt den zweiten nicht mit
    pk = A.evaluate("JSON.stringify(Object.keys(JSON.parse(paket19({store:localStorage.getItem(STORE)}).store)))"); pruef("N63.16", "Sicherung und Übertragung enthalten den zweiten Bereich nicht", '"zw"' not in pk and '"vault"' in pk, pk)
    # Passwort ändern / Kollision
    A.evaluate("([a,n])=>{tab('settings');$('pwold').value=a;$('pw1').value=n;$('pw2').value=n;$('pwform').requestSubmit($('pwform').querySelector('button:not(.eye)'))}", [PW, ZW]); A.wait_for_timeout(5000); pruef("N63.17", "Das Hauptpasswort lässt sich nicht auf das Ablenk-Passwort ändern", "Ablenk-Passwort" in A.inner_text("#error"), A.inner_text("#error"))
    A.evaluate("()=>{home();tab('settings');page('notfall')}"); A.wait_for_timeout(400); A.click("#zw19"); A.wait_for_timeout(300); A.locator("#s14in button", has_text="Passwort ändern").click(); A.wait_for_timeout(200)
    for i, v in (("zw0", PW), ("zw1", "Neues-Zelt-55"), ("zw2", "Neues-Zelt-55")): A.fill("#" + i, v)
    A.click("#s14go"); A.wait_for_timeout(6000); sperren(A); ok = auf(A, ZW, False); pruef("N63.18", "Ablenk-Passwort ändern: altes geht nicht mehr, neues öffnet dieselben Chats", ok and auf(A, "Neues-Zelt-55") and A.evaluate("me.id") == idz and hat(A, "aus-zwei", 3))
    # ---------- N64 PIN mit zweitem Bereich ----------
    p = P["Pin"][1]; ruhe(); e = einrichten(p, PW, ZW, None, PIN1); pruef("N64.1", "Die eigene PIN wird als Ablenk-PIN abgelehnt", "deine PIN" in e, e)
    e = einrichten(p, PW, ZW, None, PIN2); hid = p.evaluate("me.id"); sperren(p); v0 = db("select sum(fails) from public.pin_vault")[0][0] if db("select 1 from information_schema.columns where table_name='pin_vault' and column_name='fails'") else None
    pin(p, PIN2); ok = warte(p, "!!priv", 25); pruef("N64.2", "Ablenk-PIN öffnet den zweiten Bereich ohne einen Versuch der echten PIN zu verbrauchen", ok and p.evaluate("me.id") != hid and (v0 is None or db("select sum(fails) from public.pin_vault")[0][0] == v0), e)
    sperren(p); ok = p.is_visible("#pinpad"); pin(p, PIN1); pruef("N64.3", "Die echte PIN öffnet weiter den Hauptbereich", ok and warte(p, "!!priv", 25) and p.evaluate("me.id") == hid)
    sperren(p); auf(p, ZW); p.evaluate("()=>{$('qmode').value='pw';$('qmode').onchange();flushSave()}"); sperren(p); ok = p.is_visible("#unlock") and not p.is_visible("#pinpad"); pruef("N64.4", "Stellt der zweite Bereich auf Passwort um, zeigt die Sperre das Passwort-Feld, und das Hauptpasswort geht", ok and auf(p, PW) and p.evaluate("me.id") == hid)
    # ---------- N65 Löschen ----------
    sperren(p); p.evaluate("async()=>{}"); auf(p, PW)
    p.evaluate("async()=>{const s=b64(rnd(16));me.panic={v:2,s,h:await panicHash('Feuer-88',s,2)};me.panicOn=true;save();flushSave()}"); sperren(p); p.evaluate("lockView('pw')"); p.fill("#pin", "Feuer-88"); p.click("#unlock .main"); halt(p, "document.getElementById('intro')&&!document.getElementById('intro').hidden", 30); p.wait_for_timeout(800)
    pruef("N65.1", "Notfall-Code löscht beide Bereiche vom Gerät", p.evaluate("async()=>localStorage.getItem('onemessage-1')===null&&(await indexedDB.databases()).filter(d=>d.name.startsWith('onemessage')).length===0"), str(p.evaluate("async()=>[localStorage.length,(await indexedDB.databases()).map(d=>d.name)]")))
    sperren(A); auf(A, PW); hb = A.evaluate("me.id")
    A.evaluate("async()=>{const d='ab'.repeat(32),h=await nkSha(d);me.nkp={l:[['cd'.repeat(32),h]],n:1};me.nkNet=false;save();flushSave()}"); sperren(A); auf(A, "Neues-Zelt-55"); A.wait_for_timeout(500)
    db("insert into public.helper_fired(slot,d) values(%s,%s)", "cd" * 32, "ab" * 32); A.evaluate("nkHinten()"); ok = True
    try: halt(A, "document.getElementById('intro')&&!document.getElementById('intro').hidden", 20)
    except Exception: ok = False
    pruef("N65.2", "Löscht ein Notfall-Kontakt, während der zweite Bereich offen ist, werden beide geleert", ok and A.evaluate("localStorage.getItem('onemessage-1')") is None)
    r.evaluate("()=>{home()}"); ruhe(); r.evaluate("async([c,w])=>{delete me.q;save()}", ["", ""]); e = einrichten(r, PW, ZW); rh = r.evaluate("me.id"); r.evaluate("seiteWeg14()"); sperren(r); auf(r, ZW)
    r.evaluate("()=>{confirmBox=async()=>true;$('gonego').onclick()}"); r.wait_for_timeout(2500); halt(r, "typeof me!=='undefined'&&me&&!document.getElementById('lock').hidden", 30)
    pruef("N65.3", "Gibt es die zweite ID nicht mehr, wird nur der zweite Bereich entfernt", auf(r, ZW, False) and auf(r, PW) and r.evaluate("me.id") == rh and hat(r, "alt-Rechner", 3) and r.inner_text("#zw19s") == "Aus")
    e = einrichten(r, PW, ZW); r.evaluate("async()=>{pwFrage=async()=>true;await zwLoeschen19()}"); r.wait_for_timeout(400); sperren(r); pruef("N65.4", "Zweiten Bereich löschen: Ablenk-Passwort geht nicht mehr, Hauptbereich bleibt", auf(r, ZW, False) and auf(r, PW) and r.evaluate("me.id") == rh)
    pruef("N65.5", "Keine Skript-Fehler", not FE, " | ".join(FE[:5]))
    b.close()
n = sum(1 for x in g["ERG"] if x[0] >= "N6" and x[2]); m = sum(1 for x in g["ERG"] if x[0] >= "N6"); print(f"\n{n} von {m} bestanden"); ST.stop(); os._exit(0 if n == m else 1)
