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
