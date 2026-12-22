// onemessagesecret: Edge Function "notify" (Version 1)
// Schickt nur ein "Klingeln" ohne Inhalt an das Gerät. Der Server erfährt dabei nichts über die Nachricht.
// Aufrufe aus der App:
//   {action:"key"}                      -> öffentlicher Sendeschlüssel (VAPID)
//   {action:"test", p_id, p_token}      -> Probe an die eigenen Geräte
//   {box}                               -> klingeln beim Empfänger, wenn gerade Post für ihn kam
// Einstellungen in Supabase: "Verify JWT" AUS. Diese Datei NICHT auf GitHub legen.

const URL_DB = Deno.env.get("SUPABASE_URL")!;
const KEYS = Deno.env.get("SUPABASE_SECRET_KEYS");
const SECRET = KEYS ? JSON.parse(KEYS).default : Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "content-type, apikey, authorization",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
// Nur echte Push-Dienste (Apple, Google, Mozilla, Microsoft)
const HOSTS = /(^|\.)(fcm\.googleapis\.com|push\.apple\.com|push\.services\.mozilla\.com|notify\.windows\.com)$/;
const b64url = (d: ArrayBuffer | string) =>
  btoa(typeof d === "string" ? d : String.fromCharCode(...new Uint8Array(d)))
    .replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");

async function db(name: string, args: unknown) {
  const headers: Record<string, string> = { apikey: SECRET, "Content-Type": "application/json" };
  if (SECRET.startsWith("eyJ")) headers.Authorization = "Bearer " + SECRET;
  const r = await fetch(URL_DB + "/rest/v1/rpc/" + name, { method: "POST", headers, body: JSON.stringify(args) });
  if (!r.ok) throw new Error(name + " " + r.status + " " + await r.text());
  const t = await r.text();
  return t ? JSON.parse(t) : null;
}

// Der Sendeschlüssel wird beim ersten Aufruf selbst erzeugt und in push_config gespeichert.
let cached: { public: string; private: JsonWebKey } | null = null;
async function vapid() {
  if (cached) return cached;
  let k = await db("vapid", { p_public: null, p_private: null });
  if (!k) {
    const pair = await crypto.subtle.generateKey({ name: "ECDSA", namedCurve: "P-256" }, true, ["sign", "verify"]);
    const pub = b64url(await crypto.subtle.exportKey("raw", pair.publicKey));
    const priv = await crypto.subtle.exportKey("jwk", pair.privateKey);
    k = await db("vapid", { p_public: pub, p_private: priv });
  }
  cached = k;
  return k;
}

// Ergebnis: "ok", "gone" (Gerät abgemeldet, wird gelöscht) oder eine Fehlerbeschreibung
async function ring(endpoint: string, k: { public: string; private: JsonWebKey }): Promise<string> {
  let url: URL;
  try { url = new URL(endpoint); } catch { await db("drop_sub", { p_endpoint: endpoint }); return "gone"; }
  if (url.protocol !== "https:" || !HOSTS.test(url.hostname)) { await db("drop_sub", { p_endpoint: endpoint }); return "gone"; }
  const key = await crypto.subtle.importKey("jwk", k.private, { name: "ECDSA", namedCurve: "P-256" }, false, ["sign"]);
  const data = b64url(JSON.stringify({ typ: "JWT", alg: "ES256" })) + "." + b64url(JSON.stringify({
    aud: url.origin,
    exp: Math.floor(Date.now() / 1000) + 3600, // Apple will höchstens 1 Stunde
    sub: "https://onemessagesecretmain.github.io",
  }));
  const sig = await crypto.subtle.sign({ name: "ECDSA", hash: "SHA-256" }, key, new TextEncoder().encode(data));
  const r = await fetch(endpoint, {
    method: "POST",
    redirect: "manual",
    headers: {
      TTL: "86400",
      Urgency: "high",
      "Content-Length": "0",
      Authorization: "vapid t=" + data + "." + b64url(sig) + ", k=" + k.public,
    },
  });
  if (r.status === 404 || r.status === 410) { await db("drop_sub", { p_endpoint: endpoint }); return "gone"; }
  if (r.ok) return "ok";
  const why = (url.hostname.endsWith("apple.com") ? "Apple " : url.hostname.includes("google") ? "Google " : "") + r.status + " " + (await r.text()).slice(0, 160);
  console.log("Push-Dienst:", why);
  return why;
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: CORS });
  if (req.method !== "POST") return Response.json({ error: "Nur POST" }, { status: 405, headers: CORS });
  try {
    const body = await req.json().catch(() => ({}));

    if (body.action === "key") return Response.json({ key: (await vapid()).public }, { headers: CORS });

    if (body.action === "test") {
      const r = await db("push_test", { p_id: String(body.p_id || ""), p_token: String(body.p_token || "") });
      if (r?.wait) return Response.json({ wait: true, sent: 0 }, { headers: CORS });
      const eps: string[] = r?.endpoints || [];
      const k = await vapid();
      const res = await Promise.all(eps.map((e) => ring(e, k).catch((x) => String(x))));
      const bad = res.filter((x) => x !== "ok" && x !== "gone");
      return Response.json({ sent: res.filter((x) => x === "ok").length, failed: bad.length, why: bad[0] || "" }, { headers: CORS });
    }

    if (typeof body.box === "string" && /^[0-9a-f]{64}$/.test(body.box)) {
      const eps: string[] = await db("push_ring", { p_box: body.box }) || [];
      if (eps.length) {
        const k = await vapid();
        await Promise.allSettled(eps.map((e) => ring(e, k)));
      }
      return Response.json({ ok: true }, { headers: CORS });
    }

    return Response.json({ error: "Unbekannter Aufruf" }, { status: 400, headers: CORS });
  } catch (e) {
    console.log(String(e));
    return Response.json({ error: "Fehler" }, { status: 400, headers: CORS });
  }
});
