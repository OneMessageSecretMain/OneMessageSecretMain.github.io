// onemessagesecret: Server A = Vermittler (Cloudflare Worker), Version 1.1
// Nimmt verschlüsselte Anfragen der App an und reicht sie an Server B (Supabase "gateway") weiter.
// Er kann den Inhalt nicht lesen: Er sieht weder IDs noch Nachrichten noch, an wen etwas geht.
// Er speichert nichts. Die IP-Adresse wird nur kurz im Arbeitsspeicher für die Grenze pro Adresse
// verwendet und nie an Server B weitergegeben.
//
// Einrichten bei Cloudflare: Workers & Pages -> Create -> Worker, diesen Text einfügen, Deploy.
// Settings -> Variables and Secrets:
//   OMS_GATEWAY_URL   (Text)   https://<projekt>.supabase.co/functions/v1/gateway
//   OMS_APP_ORIGIN    (Text)   https://onemessagesecretmain.github.io
//   OMS_RELAY_SECRET  (Secret) aus dem Schlüssel-Werkzeug (gleicher Wert wie bei Supabase)
//   OMS_TAG_SECRET    (Secret) aus dem Schlüssel-Werkzeug (nur hier, nirgends sonst)
// Settings -> Observability/Logs: AUS lassen. Diese Datei enthält keine Geheimnisse.

// Gruppen: [höchstens Anfragen pro Minute und Adresse, Prüfwert an Server B mitgeben?]
const GRUPPEN = {
  read: [300, false], put: [120, false], probe: [10, false],
  login: [60, true], register: [10, true], claim: [30, true], pin: [20, true],
};
const MAX = 64 * 1024 * 1024;
let minute = 0, zaehler = new Map();
const te = new TextEncoder();
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, "0")).join("");
async function hmac(key, text) {
  const k = await crypto.subtle.importKey("raw", te.encode(key), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return hex(await crypto.subtle.sign("HMAC", k, te.encode(text)));
}

export default {
  async fetch(req, env) {
    const herkunft = req.headers.get("origin") || "";
    const cors = { "Access-Control-Allow-Origin": env.OMS_APP_ORIGIN, "Vary": "Origin", "Cache-Control": "no-store" };
    const antwort = (status, text, extra) => new Response(text ?? null, { status, headers: { ...cors, ...(extra || {}) } });
    if (!env.OMS_GATEWAY_URL || !env.OMS_RELAY_SECRET || !env.OMS_TAG_SECRET || !env.OMS_APP_ORIGIN) return antwort(500, "Nicht eingerichtet");
    const m = new URL(req.url).pathname.match(/^\/r\/([a-z]+)$/);
    if (req.method === "OPTIONS") return antwort(204, null, { "Access-Control-Allow-Methods": "POST", "Access-Control-Allow-Headers": "content-type", "Access-Control-Max-Age": "7200" });
    if (req.method !== "POST" || !m || !GRUPPEN[m[1]]) return antwort(404, "Nicht gefunden");
    if (herkunft && herkunft !== env.OMS_APP_ORIGIN) return antwort(403, "Falsche Herkunft");
    const gruppe = m[1], [grenze, mitPruefwert] = GRUPPEN[gruppe];
    const ip = req.headers.get("cf-connecting-ip") || "";

    // Grenze pro Adresse, nur im Arbeitsspeicher und jede Minute neu. Gezählt wird ein Prüfwert, nicht die IP.
    const jetzt = Math.floor(Date.now() / 60000);
    if (jetzt !== minute || zaehler.size > 20000) { minute = jetzt; zaehler = new Map() }
    const zk = (await hmac(env.OMS_TAG_SECRET, "zaehler|" + jetzt + "|" + gruppe + "|" + ip)).slice(0, 32);
    const n = (zaehler.get(zk) || 0) + 1; zaehler.set(zk, n);
    if (n > grenze) return antwort(429, "Zu viele Anfragen");

    if (Number(req.headers.get("content-length") || 0) > MAX) return antwort(413, "Zu groß");
    const body = await req.arrayBuffer();
    if (body.byteLength < 55 || body.byteLength > MAX) return antwort(400, "Ungültig");

    // Für Anmeldung, neue IDs, Schlüssel-Abruf und PIN: ein Prüfwert, der stündlich wechselt.
    // Server B kann daraus die IP nicht berechnen. Umschläge abgeben und Lesen bekommen keinen.
    const tag = mitPruefwert ? (await hmac(env.OMS_TAG_SECRET, "server-b|" + Math.floor(Date.now() / 3600000) + "|" + gruppe + "|" + ip)).slice(0, 48) : "";

    // Kleine zufällige Verzögerung gegen Zeit-Vergleiche zwischen Server A und B.
    await new Promise(r => setTimeout(r, Math.floor(Math.random() * 150)));
    let r;
    try {
      r = await fetch(env.OMS_GATEWAY_URL, {
        method: "POST", body,
        headers: {
          "content-type": "application/octet-stream", "x-om-relay": env.OMS_RELAY_SECRET, "x-om-class": gruppe, "x-om-tag": tag,
          // Adress-Kopfzeilen ausdrücklich überschreiben, damit Server B die echte IP nie bekommt.
          "cf-connecting-ip": "0.0.0.0", "x-real-ip": "0.0.0.0", "x-forwarded-for": "0.0.0.0",
        },
      });
    } catch { return antwort(502, "Server B nicht erreichbar") }
    const extra = { "content-type": "application/octet-stream" };
    // Nur für die IP-Prüfung: Die App bekommt ihre eigene Adresse zurück (nur sie, nicht Server B).
    if (gruppe === "probe") { extra["x-om-du"] = ip; extra["Access-Control-Expose-Headers"] = "x-om-du" }
    return new Response(r.body, { status: r.status, headers: { ...cors, ...extra } });
  },
};
