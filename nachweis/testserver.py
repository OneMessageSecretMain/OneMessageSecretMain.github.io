"""onemessagesecret: lokaler Nachbau von Server A und B für die Prüfungen (Version 1.1).

Startet:
  * eine frische PostgreSQL-Datenbank mit schema.sql (wie Supabase: Rolle anon, Standardrechte, Tresor),
  * einen kleinen Nachbau von Supabase-PostgREST (führt die Funktionen als anon aus, wie Supabase),
  * den ECHTEN Eingang gateway.ts (Server B) in Deno,
  * den ECHTEN Vermittler vermittler.js (Server A) in Deno.
Alles nur auf 127.0.0.1. Die Schlüssel werden für jeden Lauf neu erzeugt.
"""
import base64, http.server, json, os, secrets, subprocess, sys, tempfile, threading, time, urllib.request
import psycopg

HIER = os.path.dirname(os.path.abspath(__file__))
TESTKEY = "sb_publishable_test_" + secrets.token_hex(8)
LOG = []      # alles, was beim Nachbau von Supabase ankommt: (Pfad, Kopfzeilen, Inhalt)
HOOK = {}     # optionale Eingriffe für Prüfungen: HOOK["rpc"] = fn(name, args) -> (status, body) oder None
lock = threading.Lock()

def neuer_schluessel():
    from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey
    from cryptography.hazmat.primitives import serialization as ser
    u = lambda b: base64.urlsafe_b64encode(b).decode().rstrip("=")
    sk = X25519PrivateKey.generate()
    d = sk.private_bytes(ser.Encoding.Raw, ser.PrivateFormat.Raw, ser.NoEncryption())
    x = sk.public_key().public_bytes(ser.Encoding.Raw, ser.PublicFormat.Raw)
    return {"v": "oms-gateway-1", "kid": 1, "d": u(d), "x": u(x)}

class Stapel:
    def __init__(self, dbname, schema, pg_port=8781, gw_port=8782, relay_port=8783, app_origin="http://localhost:8799",
                 wait_ms=25000, step_ms=1500, vault=True):
        self.dbname, self.pg_port, self.gw_port, self.relay_port = dbname, pg_port, gw_port, relay_port
        self.priv = neuer_schluessel(); self.pub = {k: self.priv[k] for k in ("v", "kid", "x")}
        self.relay_secret, self.tag_secret, self.gw_secret = secrets.token_hex(32), secrets.token_hex(32), secrets.token_hex(32)
        self.RELAY = f"http://127.0.0.1:{relay_port}"; self.GATEWAY = f"http://127.0.0.1:{gw_port}"
        subprocess.run(["dropdb", "--if-exists", dbname], capture_output=True)
        subprocess.run(["createdb", dbname], check=True)
        self.conn = psycopg.connect(dbname=dbname, autocommit=True)
        self.conn.execute("""do $$ begin
          if not exists (select 1 from pg_roles where rolname='anon') then create role anon nologin; end if;
          if not exists (select 1 from pg_roles where rolname='authenticated') then create role authenticated nologin; end if;
          if not exists (select 1 from pg_roles where rolname='service_role') then create role service_role nologin; end if;
        end $$""")
        for t in ("tables", "sequences", "functions"):  # wie bei Supabase
            self.conn.execute(f"alter default privileges in schema public grant all on {t} to anon, authenticated, service_role")
        subprocess.run(["psql", "-q", "-X", "-v", "ON_ERROR_STOP=1", "-d", dbname, "-f", schema], check=True, capture_output=True)
        # Nachbau des Supabase-Tresors. Auf Supabase legt man den Eintrag mit vault.create_secret an.
        self.conn.execute("create schema if not exists vault; create table if not exists vault.decrypted_secrets (name text, decrypted_secret text)")
        if vault: self.conn.execute("insert into vault.decrypted_secrets values ('om_gateway', %s)", (self.gw_secret,))
        self.SIG = {}
        for name, args, types, retset, rett in self.conn.execute("""select proname, coalesce(proargnames, '{}'), string_to_array(oidvectortypes(proargtypes), ', '),
            proretset, prorettype::regtype::text from pg_proc where pronamespace = 'public'::regnamespace"""):
            self.SIG[name] = (dict(zip(args, types)), retset, rett)
        self._postgrest()
        env = dict(os.environ, DENO_NO_UPDATE_CHECK="1", SUPABASE_URL=f"http://127.0.0.1:{pg_port}", OMS_APIKEY=TESTKEY, OMS_RELAY_SECRET=self.relay_secret,
                   OMS_GW_SECRET=self.gw_secret, OMS_GATEWAY_KEY=json.dumps(self.priv), OMS_TEST_PORT=str(gw_port),
                   OMS_WAIT_MS=str(wait_ms), OMS_STEP_MS=str(step_ms),
                   OMS_RELAY_ENV=json.dumps({"OMS_GATEWAY_URL": self.GATEWAY, "OMS_APP_ORIGIN": app_origin,
                                             "OMS_RELAY_SECRET": self.relay_secret, "OMS_TAG_SECRET": self.tag_secret}),
                   OMS_RELAY_PORT=str(relay_port))
        self.procs = [
            subprocess.Popen(["deno", "run", "--quiet", "--allow-net", "--allow-env", os.path.join(HIER, "gateway.ts")], env=env),
            subprocess.Popen(["deno", "run", "--quiet", "--allow-net", "--allow-env", "--allow-read", os.path.join(HIER, "vermittler_lokal.mjs")], env=env),
        ]
        for url in (self.GATEWAY, self.RELAY):
            for _ in range(200):
                try: urllib.request.urlopen(url, timeout=1)
                except urllib.error.HTTPError: break
                except Exception: time.sleep(0.1)
            else: raise RuntimeError("startet nicht: " + url)

    def rpc(self, name, args, headers):
        """Wie PostgREST: Funktion als Rolle anon ausführen, mit den Kopfzeilen der Anfrage."""
        if name not in self.SIG: return 404, {"message": "Could not find the function public." + name}
        typen, retset, rett = self.SIG[name]
        teile, werte = [], []
        for k, v in args.items():
            t = typen.get(k, "text"); teile.append(f"{k} => %s::{t}")
            werte.append(json.dumps(v) if t in ("jsonb", "json") else v)
        aufruf = f"public.{name}({', '.join(teile)})"
        if retset: sql = f"select coalesce(json_agg(t), '[]'::json) from {aufruf} t"
        elif rett == "void": sql = f"select {aufruf}"
        else: sql = f"select to_json({aufruf})"
        with lock:
            try:
                with self.conn.transaction():
                    self.conn.execute("set local role anon")
                    self.conn.execute("select set_config('request.headers', %s, true)", (json.dumps(headers),))
                    row = self.conn.execute(sql, werte).fetchone()
                return 200, (None if rett == "void" and not retset else row[0])
            except psycopg.errors.InsufficientPrivilege:
                return 404, {"message": "Could not find the function public." + name}
            except Exception as e:
                return 400, {"message": str(e).split("\n")[0]}

    def db(self, sql, *w):
        with lock:
            cur = self.conn.execute(sql, w)
            return cur.fetchall() if cur.description else []

    def _postgrest(self):
        st = self
        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def do_POST(self):
                body = self.rfile.read(int(self.headers.get("content-length") or 0))
                kopf = {k.lower(): v for k, v in self.headers.items()}
                LOG.append((self.path, kopf, body))
                if kopf.get("apikey") != TESTKEY: return self._send(401, {"message": "Invalid API key"})
                if self.path == "/functions/v1/notify": return self._send(200, {"sent": 0})
                if not self.path.startswith("/rest/v1/rpc/"): return self._send(404, {"message": "not found"})
                name = self.path.rsplit("/", 1)[1]
                args = json.loads(body or b"{}")
                res = HOOK["rpc"](name, args) if HOOK.get("rpc") else None
                status, res = res if res else st.rpc(name, args, kopf)
                self._send(status, res)
            def _send(self, status, res):
                b = b"" if res is None else json.dumps(res).encode()
                self.send_response(status); self.send_header("content-type", "application/json"); self.send_header("content-length", str(len(b))); self.end_headers(); self.wfile.write(b)
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", self.pg_port), H)
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def stop(self):
        for p in self.procs: p.terminate()
        for p in self.procs:
            try: p.wait(5)
            except Exception: p.kill()
        self.httpd.shutdown(); self.conn.close()
        subprocess.run(["dropdb", "--if-exists", self.dbname], capture_output=True)
