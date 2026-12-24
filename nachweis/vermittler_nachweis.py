#!/usr/bin/env python3
"""onemessagesecret: Nachweis für Server A (Vermittler) und Server B (Eingang), Version 1.2.

Startet den echten Vermittler (vermittler.js) und den echten Eingang (gateway.ts) in Deno vor einer
frischen Datenbank mit schema.sql und greift sie an: falsche Geheimnisse, veränderte Bytes, getarnte
Funktionen, verbotene Funktionen, zu viele Anfragen. Prüft außerdem, dass Server B nie eine echte IP sieht.
Die Gegenseite (wie die App) ist hier unabhängig gebaut: HPKE aus pyhpke (umschlag.py).

Aufruf:  python3 vermittler_nachweis.py
Braucht: Python 3.10+, psycopg, pyhpke, cryptography, deno, PostgreSQL 15+ (PGHOST/PGPORT/PGUSER).
Ergebnis: Ausgabe hier und Datei bericht_vermittler.md.
"""
import json, os, re, sys, threading, time, urllib.request, urllib.error
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
import testserver, umschlag

ERG = []
def pruef(nr, aussage, ok, info=""):
    ERG.append((nr, aussage, bool(ok), info)); print(("BESTANDEN" if ok else "FEHLER   "), nr, aussage, ("  [" + str(info) + "]") if info and not ok else "", flush=True)

ST = testserver.Stapel("onemessage_vermittler_nachweis", os.path.join(HIER, "schema.sql"), wait_ms=6000, step_ms=1000)
ORIGIN = "http://localhost:8799"

def post(url, body, headers=None, timeout=40):
    q = urllib.request.Request(url, data=body, method="POST", headers=headers or {})
    try:
        with urllib.request.urlopen(q, timeout=timeout) as r: return r.status, r.read(), dict(r.headers)
    except urllib.error.HTTPError as e: return e.code, e.read(), dict(e.headers)

def ruf(f, a, gruppe=None, ip="198.51.100.10", extra=None, origin=ORIGIN, roh=None):
    """Wie die App: verschließen, an Server A schicken, Antwort öffnen."""
    obj = {"f": f, "a": a, **(extra or {})}
    req, auf = umschlag.schliessen(ST.pub, obj)
    if roh: req = roh(req)
    gruppe = gruppe or {"register": "register", "login": "login", "olm_claim2": "claim", "pin_unlock2": "pin", "inbox_put2": "put", "@herkunft": "probe"}.get(f, "read")
    h = {"Content-Type": "text/plain", "cf-connecting-ip": ip}
    if origin: h["Origin"] = origin
    s, b, hd = post(ST.RELAY + "/r/" + gruppe, req, h)
    if s != 200: return s, None, hd, req
    return s, auf(b), hd, req

A = "a" * 64; B = "b" * 64
try:
    # ---------- V1 Grundweg ----------
    n0 = len(testserver.LOG)
    s, o, _, req = ruf("register", {"p_id": A, "p_key": "SCHLUESSEL-A", "p_token": "TOKEN-A"})
    s2, o2, _, _ = ruf("get_key", {"p_id": A})
    pruef("V1.1", "Der Weg App -> Server A -> Server B -> Datenbank funktioniert (neue ID anlegen, Schlüssel abrufen)",
          s == 200 and o["s"] == 200 and s2 == 200 and json.loads(o2["b"]) == "SCHLUESSEL-A", (s, o, s2, o2))
    pruef("V1.2", "Server A bekommt nur verschlüsselte Bytes: keine ID, kein Schlüssel, kein Funktionsname im Klartext",
          all(x not in req for x in (A.encode(), b"SCHLUESSEL-A", b"TOKEN-A", b"register", b"p_id")))
    pruef("V1.3", "Größen sind gepolstert: kleine Anfragen sind alle gleich groß (Kopf + 1 KB)",
          len(req) == 7 + 32 + 1024 + 16 and len(umschlag.schliessen(ST.pub, {"f": "get_key", "a": {"p_id": "x"}})[0]) == len(req))

    # ---------- V2 Keine echte IP bei Server B ----------
    IP = "198.51.100.77"
    n0 = len(testserver.LOG)
    for f, a in (("get_key", {"p_id": A}), ("register", {"p_id": "c" * 64, "p_key": "K", "p_token": "T"}), ("login", {"p_id": A, "p_otp": "0" * 64})):
        ruf(f, a, ip=IP)
    neu = testserver.LOG[n0:]
    pruef("V2.1", "Server B (Supabase) bekommt die IP-Adresse des Handys in keiner einzigen Kopfzeile und in keinem Inhalt",
          neu and not any(IP in json.dumps(k) or IP.encode() in b for _, k, b in neu), [k for _, k, _ in neu][:1])
    s, o, hd, _ = ruf("@herkunft", {}, ip=IP)
    seen = json.loads(o["b"])["seen"] if o else None
    pruef("V2.2", "IP-Prüfung: Server B meldet, welche Adressen bei ihm ankommen; die echte ist nicht dabei, das Handy bekommt seine eigene zum Vergleich",
          s == 200 and IP not in json.dumps(seen) and hd.get("x-om-du") == IP, (seen, hd.get("x-om-du")))
    pruef("V2.3", "Server B bekommt für Anmeldung und neue IDs nur einen Prüfwert von Server A, nicht die IP",
          all(re.fullmatch(r"[0-9a-f]{48}", k.get("x-om-tag", "")) for p, k, _ in neu if p.endswith(("/register", "/login"))))
    pruef("V2.4", "Für Lesen und Umschläge abgeben bekommt Server B gar keinen Prüfwert (kann Absender nicht gruppieren)",
          all(not k.get("x-om-tag") for p, k, _ in neu if p.endswith("/get_key")))

    # ---------- V3 Angriffe auf Server B ----------
    req, _ = umschlag.schliessen(ST.pub, {"f": "get_key", "a": {"p_id": A}})
    s1, _, _ = post(ST.GATEWAY, req, {"x-om-class": "read"})
    s2, _, _ = post(ST.GATEWAY, req, {"x-om-class": "read", "x-om-relay": "falsch" * 10})
    s3, _, _ = post(ST.GATEWAY, req, {"x-om-class": "read", "x-om-relay": ST.relay_secret[:-1] + ("1" if ST.relay_secret[-1] == "0" else "0")})
    pruef("V3.1", "Direkt an Server B ohne Server A: abgewiesen (ohne Geheimnis, falsches, fast richtiges)", (s1, s2, s3) == (403, 403, 403), (s1, s2, s3))
    n0 = len(testserver.LOG)
    s, o, _, _ = ruf("get_key", {"p_id": A}, roh=lambda r: r[:-20] + bytes([r[-20] ^ 1]) + r[-19:])
    pruef("V3.2", "Ein verändertes Byte in der Anfrage: Server B lehnt ab, die Datenbank wird nicht gefragt", s == 400 and len(testserver.LOG) == n0, s)
    s, o, _, _ = ruf("get_key", {"p_id": A}, roh=lambda r: bytes([9]) + r[1:])
    pruef("V3.3", "Anfrage für einen anderen Schlüssel: abgelehnt", s == 400, s)
    n0 = ST.db("select count(*) from public.users")[0][0]
    s, o, _, _ = ruf("register", {"p_id": "d" * 64, "p_key": "K", "p_token": "T"}, gruppe="read")
    pruef("V3.4", "Neue ID als harmloses Lesen getarnt (um die Grenze zu umgehen): abgelehnt, keine ID angelegt",
          s == 200 and o["s"] == 400 and "Gruppe" in o["b"] and ST.db("select count(*) from public.users")[0][0] == n0, o)
    schlecht = []
    for f in ("purge_one", "purge_idle", "rate_check", "vapid", "push_ring", "gw_ok", "ip_tag", "check_login", "inbox_put", "../rpc/purge_idle", "@notify2"):
        s, o, _, _ = ruf(f, {"p_id": A})
        if not (s == 200 and o["s"] == 404): schlecht.append((f, s, o))
    pruef("V3.5", "Interne und unbekannte Funktionen sind über den Eingang nicht aufrufbar (11 Versuche)", not schlecht, schlecht)
    s, o, _, _ = ruf("get_key", [1, 2])
    pruef("V3.6", "Unsinniger Inhalt (Liste statt Angaben): sauber abgelehnt", s == 200 and o["s"] == 404, o)
    req, auf = umschlag.schliessen(ST.pub, {"f": "get_key", "a": {"p_id": A}})
    s, b, _ = post(ST.RELAY + "/r/read", req, {"Content-Type": "text/plain", "Origin": ORIGIN})
    kaputt = b[:-5] + bytes([b[-5] ^ 1]) + b[-4:]
    try: auf(kaputt); ok = False
    except Exception: ok = True
    pruef("V3.7", "Eine unterwegs veränderte Antwort erkennt die App sofort (Server A kann keine Antworten fälschen)", ok)
    s, _, _, _ = ruf("get_key", {"p_id": A}, origin="https://boese.example")
    pruef("V3.8", "Server A nimmt im Browser nur Anfragen von der eigenen App-Seite an", s == 403, s)

    # ---------- V4 Grenzen ----------
    if time.time() % 60 > 45: time.sleep(61 - time.time() % 60)  # Zähler von Server A läuft pro Minute
    an = []
    for i in range(12):
        s, o, _, _ = ruf("register", {"p_id": f"{i:064x}", "p_key": "K", "p_token": "T"}, ip="198.51.100.200")
        an.append((s, o and o["s"]))
    pruef("V4.1", "Grenze pro Adresse bei Server B: 5 neue IDs pro Stunde, danach abgelehnt", [x for x in an[:7]].count((200, 200)) == 5, an[:7])
    pruef("V4.2", "Grenze pro Adresse bei Server A: mehr als 10 Neuanmelde-Anfragen pro Minute werden schon dort gestoppt", an[10][0] == 429 and an[9][0] == 200, an[9:])
    s, o, _, _ = ruf("register", {"p_id": "e" * 64, "p_key": "K", "p_token": "T"}, ip="198.51.100.201")
    pruef("V4.3", "Eine andere Adresse ist davon nicht betroffen", s == 200 and o["s"] == 200, (s, o))
    tags = ST.db("select count(distinct ip_hash) from public.rate_log where kind = 'register'")[0][0]
    pruef("V4.4", "Server B speichert nur Prüfwerte: verschiedene Adressen ergeben verschiedene Werte, keine IP in der Datenbank",
          tags >= 3 and not ST.db("select 1 from public.rate_log where ip_hash like '%%198.51%%'"))

    # ---------- V5 Wartende Abfrage ----------
    ruf("register", {"p_id": B, "p_key": "SCHLUESSEL-B", "p_token": "TOKEN-B"}, ip="198.51.100.30")
    tokB = None
    import hashlib
    x = "11" * 32; tip = x
    for _ in range(10): tip = hashlib.sha256(bytes.fromhex(tip)).hexdigest()
    ST.db("update public.users set chain_tip = %s where id = %s", tip, B)
    otp = x
    for _ in range(9): otp = hashlib.sha256(bytes.fromhex(otp)).hexdigest()
    s, o, _, _ = ruf("login", {"p_id": B, "p_otp": otp}, ip="198.51.100.30")
    tokB = json.loads(o["b"]) if o and o["s"] == 200 else None
    n0 = len(testserver.LOG); t0 = time.time()
    s, o, _, _ = ruf("inbox_take", {"p_id": B, "p_token": tokB}, extra={"w": 1})
    dauer = time.time() - t0; aufrufe = sum(1 for p, _, _ in testserver.LOG[n0:] if p.endswith("/inbox_take"))
    pruef("V5.1", "Leerer Briefkasten: Server B wartet (Test: 6 s) und fragt intern nach, die App macht dabei nur 1 Anfrage",
          tokB and s == 200 and o["b"] == "[]" and 5 <= dauer <= 9 and 4 <= aufrufe <= 7, (tokB, dauer, aufrufe, o))
    ergebnis = {}
    def warten():
        t = time.time(); _, oo, _, _ = ruf("inbox_take", {"p_id": B, "p_token": tokB}, extra={"w": 1}); ergebnis["t"] = time.time() - t; ergebnis["o"] = oo
    th = threading.Thread(target=warten); th.start(); time.sleep(2.0)
    import base64 as _b
    env = ("UMSCHLAG" + "A" * 2856)[:2856]
    pow_ = ST.db("""select n from generate_series(0, 2000000) n where
        get_byte(sha256(convert_to(%s || ':' || encode(sha256(convert_to(%s,'UTF8')),'hex') || ':' || n::text,'UTF8')),0)=0
        and get_byte(sha256(convert_to(%s || ':' || encode(sha256(convert_to(%s,'UTF8')),'hex') || ':' || n::text,'UTF8')),1)<4 limit 1""", B, env, B, env)[0][0]
    s, o, _, _ = ruf("inbox_put2", {"p_box": B, "p_env": env, "p_pow": str(pow_)}, ip="198.51.100.31")
    th.join(20)
    pruef("V5.2", "Kommt während des Wartens Post, antwortet Server B sofort (unter 2 Sekunden nach dem Einwerfen)",
          o and o["s"] == 200 and ergebnis.get("o") and env in ergebnis["o"]["b"] and ergebnis["t"] < 2.0 + 2.0, (o, ergebnis))
    pc = ST.db("select box, klein from public.put_count"); rl = ST.db("select count(*) from public.rate_log where kind in ('put','gross')")[0][0]
    pruef("V5.3", "Umschläge abgeben: Server B zählt nur pro Empfänger-Briefkasten, kein Wert zum Absender",
          rl == 0 and B in [b for b, _ in pc], (rl, pc))

    # ---------- V7 Version 1.2 ----------
    def viele(ips, gruppe):
        return [post(ST.RELAY + "/r/" + gruppe, bytes(60), {"cf-connecting-ip": ip, "Content-Type": "text/plain", "Origin": ORIGIN})[0] for ip in ips]
    while time.time() % 60 > 40: time.sleep(1)
    a = viele([f"2001:db8:1:2::{i:x}" for i in range(1, 16)], "register"); b = viele([f"2001:db8:1:{i:x}::1" for i in range(3, 9)], "register")
    pruef("V7.1", "IPv6: Alle Adressen eines Anschlusses (/64) teilen sich eine Grenze, andere Anschlüsse sind nicht betroffen",
          a.count(429) == 5 and 429 not in b, (a, b))
    g = [post(ST.RELAY + "/r/" + gr, bytes(n), {"cf-connecting-ip": "198.51.100.77", "Content-Type": "text/plain", "Origin": ORIGIN})[0] for gr, n in (("put", 800001), ("register", 270001), ("put", 786487))]
    pruef("V7.2", "Zu große Anfragen weist Server A sofort ab, der größte echte Umschlag der App passt", g[0] == 413 and g[1] == 413 and g[2] != 413, g)

    # ---------- V6 Ohne Tresor-Eintrag ----------
    ST.db("delete from vault.decrypted_secrets"); t6 = ST.db("select now()")[0][0]
    for i in range(3): ruf("register", {"p_id": f"f{i:063x}", "p_key": "K", "p_token": "T"}, ip=f"198.51.100.{100+i}")
    ST.db("insert into vault.decrypted_secrets values ('om_gateway', %s)", ST.gw_secret)
    n6 = ST.db("select count(*), count(distinct ip_hash) from public.rate_log where kind = 'register' and at >= %s", t6)[0]
    pruef("V6.1", "Fehlt der Tresor-Eintrag, wird der Prüfwert von Server A nicht anerkannt: alle Handys teilen sich einen strengen Topf (sicherer Standard)",
          n6 == (3, 1), n6)
finally:
    ST.stop()

ok = sum(1 for e in ERG if e[2])
print(f"\nErgebnis: {ok} von {len(ERG)} bestanden")
with open(os.path.join(HIER, "bericht_vermittler.md"), "w", encoding="utf-8") as f:
    f.write("# Nachweis Server A (Vermittler) und Server B (Eingang), Version 1.2\n\n")
    f.write(f"Erzeugt mit vermittler_nachweis.py am {time.strftime('%d.%m.%Y %H:%M')}.\n\n**Ergebnis: {ok} von {len(ERG)} bestanden**\n\n| Nr | Prüfung | Ergebnis |\n|---|---|---|\n")
    for nr, a, g, info in ERG: f.write(f"| {nr} | {a} | {'bestanden' if g else 'FEHLER'} |\n")
sys.exit(0 if ok == len(ERG) else 1)
