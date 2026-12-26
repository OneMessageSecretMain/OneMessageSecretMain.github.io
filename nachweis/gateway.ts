// @ts-nocheck
// onemessagesecret: Edge Function "gateway" = Server B, Eingang (Version 1.3: Notfall-Kontakte)
// Bekommt von Server A (Cloudflare) nur verschlüsselte Anfragen, öffnet sie, ruft die freigegebenen
// Server-Funktionen auf und schickt die Antwort verschlüsselt zurück. Server B sieht dabei nie die
// echte IP-Adresse eines Handys, nur die von Server A. Es wird nichts protokolliert.
//
// Einrichten in Supabase: Edge Functions -> neue Funktion, Name genau "gateway", diesen Text einfügen,
// "Verify JWT" AUS. Unter Edge Functions -> Secrets (Werte aus dem Schlüssel-Werkzeug):
//   OMS_GATEWAY_KEY   privater Schlüssel von Server B
//   OMS_RELAY_SECRET  Geheimnis zwischen Server A und B
//   OMS_GW_SECRET     Geheimnis zwischen Eingang und Datenbank (gleicher Wert wie im Tresor om_gateway)
// Diese Datei enthält KEINE Geheimnisse und darf offen liegen.

// onemessagesecret: Umschlag für den Weg App -> Server A -> Server B (Version 1.1)
// Nach dem Vorbild von Oblivious HTTP (RFC 9458) mit HPKE (RFC 9180):
// DHKEM(X25519, HKDF-SHA256), HKDF-SHA256, AES-128-GCM, Modus "base".
// Server A sieht nur verschlüsselte Bytes. Nur Server B kann sie öffnen.
// Läuft gleich im Browser und in Deno (nur crypto.subtle, keine fremden Bibliotheken).
const OMX = (() => {
  const S = crypto.subtle, te = new TextEncoder(), X = { name: "X25519" };
  const cat = (...a) => { let n = 0; for (const x of a) n += x.length; const o = new Uint8Array(n); let i = 0; for (const x of a) { o.set(x, i); i += x.length } return o };
  const i2 = (n, l) => { const o = new Uint8Array(l); for (let i = l - 1; i >= 0; i--) { o[i] = n & 255; n = Math.floor(n / 256) } return o };
  const E = new Uint8Array(0), KEM = 0x20, KDF = 1, AEAD = 1;
  const SKEM = cat(te.encode("KEM"), i2(KEM, 2)), SH = cat(te.encode("HPKE"), i2(KEM, 2), i2(KDF, 2), i2(AEAD, 2)), V1 = te.encode("HPKE-v1");
  const LREQ = te.encode("onemessagesecret request"), LRES = te.encode("onemessagesecret response");
  // HMAC mit leerem Schlüssel ist laut Definition gleich HMAC mit Nullen; WebCrypto mag keinen leeren Schlüssel.
  const hmac = async (k, d) => new Uint8Array(await S.sign("HMAC", await S.importKey("raw", k.length ? k : new Uint8Array(32), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]), d));
  const extract = (salt, ikm) => hmac(salt, ikm);
  async function expand(prk, info, L) { let t = E, o = E; for (let i = 1; o.length < L; i++) { t = await hmac(prk, cat(t, info, new Uint8Array([i]))); o = cat(o, t) } return o.slice(0, L) }
  const lext = (s, salt, l, ikm) => extract(salt, cat(V1, s, te.encode(l), ikm));
  const lexp = (s, prk, l, info, L) => expand(prk, cat(i2(L, 2), V1, s, te.encode(l), info), L);
  async function dh(sk, pkRaw) {
    if (!(pkRaw instanceof Uint8Array) || pkRaw.length !== 32) throw new Error("Schlüssel ungültig");
    const v = new Uint8Array(await S.deriveBits({ name: "X25519", public: await S.importKey("raw", pkRaw, X, false, []) }, sk, 256));
    if (v.every(b => b === 0)) throw new Error("Schlüssel ungültig");
    return v;
  }
  async function shared(dhv, enc, pkR) { return lexp(SKEM, await lext(SKEM, E, "eae_prk", dhv), "shared_secret", cat(enc, pkR), 32) }
  async function schedule(ss, info) {
    const ctx = cat(new Uint8Array([0]), await lext(SH, E, "psk_id_hash", E), await lext(SH, E, "info_hash", info));
    const sec = await lext(SH, ss, "secret", E);
    return { key: await lexp(SH, sec, "key", ctx, 16), nonce: await lexp(SH, sec, "base_nonce", ctx, 12), exp: await lexp(SH, sec, "exp", ctx, 32) };
  }
  const gcm = async (k, n, d, open) => new Uint8Array(await S[open ? "decrypt" : "encrypt"]({ name: "AES-GCM", iv: n, tagLength: 128 }, await S.importKey("raw", k, "AES-GCM", false, [open ? "decrypt" : "encrypt"]), d));
  const hdr = kid => cat(new Uint8Array([kid & 255]), i2(KEM, 2), i2(KDF, 2), i2(AEAD, 2));
  // Antwort-Schlüssel wie RFC 9458 Abschnitt 4.4, nur mit eigener Bezeichnung.
  async function respKeys(ks, enc, rn) {
    const prk = await extract(cat(enc, rn), await lexp(SH, ks.exp, "sec", LRES, 16));
    return { k: await expand(prk, te.encode("key"), 16), n: await expand(prk, te.encode("nonce"), 12) };
  }
  // Polster: Server A soll an der Größe möglichst wenig ablesen können.
  function pad(b) {
    const L = b.length + 4; let n = 1024;
    while (n < L && n < 262144) n *= 4;
    if (n < L) n = Math.ceil(L / 262144) * 262144;
    const o = new Uint8Array(n); o.set(i2(b.length, 4)); o.set(b, 4); return o;
  }
  function unpad(o) {
    if (o.length < 4) throw new Error("Antwort ungültig");
    const n = ((o[0] << 24) >>> 0) + (o[1] << 16) + (o[2] << 8) + o[3];
    if (n > o.length - 4) throw new Error("Antwort ungültig");
    return o.slice(4, 4 + n);
  }
  // App-Seite: Anfrage verschließen. Gibt die Bytes und eine Funktion zum Öffnen der Antwort zurück.
  async function seal(pkR, kid, pt) {
    const e = await S.generateKey(X, true, ["deriveBits"]);
    const enc = new Uint8Array(await S.exportKey("raw", e.publicKey));
    const h = hdr(kid), ks = await schedule(await shared(await dh(e.privateKey, pkR), enc, pkR), cat(LREQ, new Uint8Array([0]), h));
    const ct = await gcm(ks.key, ks.nonce, pad(pt));
    return {
      req: cat(h, enc, ct),
      async open(resp) {
        if (!(resp instanceof Uint8Array) || resp.length < 16 + 16) throw new Error("Antwort ungültig");
        const r = await respKeys(ks, enc, resp.slice(0, 16));
        return unpad(await gcm(r.k, r.n, resp.slice(16), true));
      },
    };
  }
  // Server-B-Seite: Anfrage öffnen. Gibt den Inhalt und eine Funktion zum Verschließen der Antwort zurück.
  async function open(skR, pkR, kid, req) {
    if (!(req instanceof Uint8Array) || req.length < 7 + 32 + 16) throw new Error("Anfrage ungültig");
    const h = req.slice(0, 7);
    if (h[0] !== (kid & 255) || h[1] !== 0 || h[2] !== KEM || h[3] !== 0 || h[4] !== KDF || h[5] !== 0 || h[6] !== AEAD) throw new Error("Falscher Schlüssel");
    const enc = req.slice(7, 39);
    const ks = await schedule(await shared(await dh(skR, enc), enc, pkR), cat(LREQ, new Uint8Array([0]), h));
    const pt = unpad(await gcm(ks.key, ks.nonce, req.slice(39), true));
    return {
      pt,
      async respond(body) {
        const rn = crypto.getRandomValues(new Uint8Array(16)), r = await respKeys(ks, enc, rn);
        return cat(rn, await gcm(r.k, r.n, pad(body)));
      },
    };
  }
  // Nur für Prüfungen: Export-Wert (zum Abgleich mit fremden HPKE-Bibliotheken).
  async function _probe(pkR, kid, ptRaw) {
    const e = await S.generateKey(X, true, ["deriveBits"]);
    const enc = new Uint8Array(await S.exportKey("raw", e.publicKey));
    const info = cat(LREQ, new Uint8Array([0]), hdr(kid)), ks = await schedule(await shared(await dh(e.privateKey, pkR), enc, pkR), info);
    return { enc, info, ct: await gcm(ks.key, ks.nonce, ptRaw), exp: await lexp(SH, ks.exp, "sec", LRES, 16) };
  }
  return { seal, open, pad, unpad, _probe, cat };
})();

// ---------------------------------------------------------------------------------------------
const ENV = (k: string) => (globalThis as any).Deno?.env.get(k) ?? "";
const URL_DB = ENV("SUPABASE_URL");
const PUB = ENV("OMS_APIKEY") || (() => { try { return JSON.parse(ENV("SUPABASE_PUBLISHABLE_KEYS") || "{}").default || "" } catch { return "" } })() || ENV("SUPABASE_ANON_KEY");
const RELAY_SECRET = ENV("OMS_RELAY_SECRET"), GW_SECRET = ENV("OMS_GW_SECRET");
const WAIT_MS = Number(ENV("OMS_WAIT_MS") || 8000), STEP_MS = Number(ENV("OMS_STEP_MS") || 1500);
const te = new TextEncoder(), td = new TextDecoder();

// Welche Funktionen die App über den Eingang aufrufen darf, und zu welcher Gruppe sie gehören.
// Die Gruppe sieht Server A im Pfad (für seine Grenze pro Adresse). Stimmt sie nicht, wird abgelehnt,
// damit niemand eine Neuanmeldung als harmloses Lesen tarnen kann.
const ERLAUBT: Record<string, string> = {
  register: "register", login: "login", olm_claim2: "claim", pin_unlock2: "pin", inbox_put2: "put",
  chain_setup: "read", delete_account: "read", delete_messages: "read", get_key: "read", inbox_ack: "read",
  inbox_take: "read", logout: "read", olm_count: "read", olm_identity: "read", olm_publish: "read",
  pin_clear: "read", pin_setup2: "read", pq_get: "read", pq_publish: "read", remove_sub: "read",
  nk_set: "read", nk_check: "read", nk_fire: "pin", report_bug: "read", report_user: "read", save_sub: "read", touch: "read", verify_cancel: "read",
  verify_put: "read", verify_take: "read", "@notify": "read", "@herkunft": "probe",
};

function gleich(a: string, b: string) {
  if (!a || !b || a.length !== b.length) return false;
  let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i); return d === 0;
}
let KEY: Promise<{ sk: CryptoKey; pk: Uint8Array; kid: number }> | null = null;
function schluessel() {
  if (!KEY) KEY = (async () => {
    const j = JSON.parse(ENV("OMS_GATEWAY_KEY"));
    if (j.v !== "oms-gateway-1" || typeof j.d !== "string" || typeof j.x !== "string" || !(j.kid >= 0 && j.kid < 256)) throw new Error("Schlüssel");
    const raw = (s: string) => Uint8Array.from(atob(s.replace(/-/g, "+").replace(/_/g, "/")), c => c.charCodeAt(0));
    const pk = raw(j.x);
    let sk: CryptoKey;
    try { sk = await crypto.subtle.importKey("jwk", { kty: "OKP", crv: "X25519", d: j.d, x: j.x }, { name: "X25519" }, false, ["deriveBits"]) }
    catch { // falls eine ältere Laufzeit JWK für X25519 nicht kann: gleicher Schlüssel im PKCS#8-Format
      const p8 = new Uint8Array([0x30, 0x2e, 0x02, 0x01, 0x00, 0x30, 0x05, 0x06, 0x03, 0x2b, 0x65, 0x6e, 0x04, 0x22, 0x04, 0x20, ...raw(j.d)]);
      sk = await crypto.subtle.importKey("pkcs8", p8, { name: "X25519" }, false, ["deriveBits"]);
    }
    if (pk.length !== 32) throw new Error("Schlüssel");
    return { sk, pk, kid: j.kid };
  })();
  return KEY;
}
const nichts = (status: number) => new Response(null, { status, headers: { "cache-control": "no-store" } });
const schlaf = (ms: number) => new Promise(r => setTimeout(r, ms));

async function rpc(name: string, args: unknown, tag: string) {
  const headers: Record<string, string> = { apikey: PUB, "Content-Type": "application/json", "x-om-gw": GW_SECRET };
  if (tag) headers["x-om-tag"] = tag;
  if (PUB.startsWith("eyJ")) headers.Authorization = "Bearer " + PUB;
  const r = await fetch(URL_DB + "/rest/v1/rpc/" + name, { method: "POST", headers, body: JSON.stringify(args) });
  return { s: r.status, b: await r.text() };
}

export async function handle(req: Request): Promise<Response> {
  if (req.method !== "POST") return nichts(405);
  // Nur Server A kennt dieses Geheimnis. Direkte Anfragen von Handys werden abgewiesen.
  if (!RELAY_SECRET || !gleich(req.headers.get("x-om-relay") || "", RELAY_SECRET)) return nichts(403);
  const cls = req.headers.get("x-om-class") || "", tag = req.headers.get("x-om-tag") || "";
  if (tag && !/^[0-9a-f]{32,64}$/.test(tag)) return nichts(400);
  if (Number(req.headers.get("content-length") || 0) > 64 * 1024 * 1024) return nichts(413);
  const body = new Uint8Array(await req.arrayBuffer());
  if (body.length > 64 * 1024 * 1024) return nichts(413);
  let k, o;
  try { k = await schluessel() } catch { return nichts(500) }
  try { o = await OMX.open(k.sk, k.pk, k.kid, body) } catch { return nichts(400) }
  // Ab hier ist alles verschlüsselt, auch Fehler: Server A erfährt nicht einmal, ob etwas schiefging.
  const zu = async (s: number, b: string) => new Response(await o.respond(te.encode(JSON.stringify({ s, b }))),
    { status: 200, headers: { "content-type": "application/octet-stream", "cache-control": "no-store" } });
  let m: any;
  try { m = JSON.parse(td.decode(o.pt)) } catch { return zu(400, '{"message":"Anfrage ungültig"}') }
  const f = m && typeof m.f === "string" ? m.f : "", a = m && m.a && typeof m.a === "object" && !Array.isArray(m.a) ? m.a : null;
  if (!(f in ERLAUBT) || !a) return zu(404, '{"message":"Unbekannte Funktion"}');
  if (ERLAUBT[f] !== cls) return zu(400, '{"message":"Falsche Gruppe"}');
  try {
    if (f === "@herkunft") {
      // IP-Prüfung: Welche Adress-Kopfzeilen kommen hier an? Die App vergleicht das mit ihrer eigenen IP.
      const seen: string[] = [];
      for (const [h, v] of req.headers) if (/(^|-)(ip|for|forwarded|client|real)(-|$)/i.test(h) || /^cf-connecting/i.test(h)) seen.push(v);
      return zu(200, JSON.stringify({ seen }));
    }
    if (f === "@notify") {
      const r = await fetch(URL_DB + "/functions/v1/notify", { method: "POST", headers: { apikey: PUB, "Content-Type": "application/json" }, body: JSON.stringify(a) });
      return zu(r.status, await r.text());
    }
    if (f === "inbox_take" && m.w === 1) {
      // Wartende Abfrage: bis zu 25 Sekunden hier warten und intern nachschauen. Spart Aufrufe.
      const ende = Date.now() + WAIT_MS;
      for (;;) {
        const r = await rpc(f, a, tag);
        if (r.s !== 200 || (r.b.trim() !== "[]" && r.b.trim() !== "") || Date.now() + STEP_MS > ende || req.signal?.aborted) return zu(r.s, r.b);
        await schlaf(STEP_MS + Math.random() * 400);
      }
    }
    const r = await rpc(f, a, tag);
    return zu(r.s, r.b);
  } catch {
    return zu(502, '{"message":"Server nicht erreichbar"}');
  }
}
const _P = ENV("OMS_TEST_PORT");
if (_P) (globalThis as any).Deno.serve({ port: Number(_P), hostname: "127.0.0.1", onListen() {} }, handle);
else (globalThis as any).Deno?.serve?.(handle);
