// onemessagesecret: Server A = Vermittler (Cloudflare Worker), Version 1.2
// Neu in 1.2: Grenzen gelten bei IPv6 pro Anschluss (/64) statt pro Adresse. Zu große Anfragen werden abgewiesen.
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
// Der größte Umschlag der App hat verpackt 786.487 Bytes, alles andere bleibt unter 262.199.
const MAX = g => g === "put" ? 800000 : 270000;
let minute = 0, zaehler = new Map();
const te = new TextEncoder();
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, "0")).join("");
async function hmac(key, text) {
  const k = await crypto.subtle.importKey("raw", te.encode(key), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return hex(await crypto.subtle.sign("HMAC", k, te.encode(text)));
}

const DEUTUNG = {
  400: "RICHTIG: Server B antwortet, Geheimnis und Schlüssel passen",
  401: "FEHLER: Bei Supabase ist die JWT-Überprüfung der Funktion noch AN",
  403: "FEHLER: OMS_RELAY_SECRET ist bei Cloudflare und Supabase nicht gleich",
  404: "FEHLER: OMS_GATEWAY_URL stimmt nicht (Funktion unter dieser Adresse nicht gefunden)",
  500: "FEHLER: OMS_GATEWAY_KEY bei Supabase fehlt oder ist falsch eingefügt",
};
async function pruefen(req, env, cors) {
  const zeilen = ["onemessagesecret - Prüfung Server A -> Server B", ""];
  const ip = req.headers.get("cf-connecting-ip") || "";
  const jetzt = Math.floor(Date.now() / 60000);
  if (jetzt !== minute || zaehler.size > 20000) { minute = jetzt; zaehler = new Map() }
  const zk = "pruefen|" + (await hmac(env.OMS_TAG_SECRET || "-", jetzt + "|" + ip)).slice(0, 32);
  const n = (zaehler.get(zk) || 0) + 1; zaehler.set(zk, n);
  if (n > 5) return new Response("Bitte eine Minute warten.", { status: 429, headers: cors });
  for (const k of ["OMS_GATEWAY_URL", "OMS_APP_ORIGIN", "OMS_RELAY_SECRET", "OMS_TAG_SECRET"]) zeilen.push(k + ": " + (env[k] ? "vorhanden" : "FEHLT"));
  const url = String(env.OMS_GATEWAY_URL || "");
  zeilen.push("OMS_GATEWAY_URL beginnt mit https:// : " + (url.startsWith("https://") ? "ja" : "NEIN"));
  zeilen.push("OMS_APP_ORIGIN ohne / am Ende: " + (env.OMS_APP_ORIGIN && !String(env.OMS_APP_ORIGIN).endsWith("/") ? "ja" : "NEIN"));
  zeilen.push("");
  for (const [name, extra] of [["Weg wie in der App (Adressen überschrieben)", { "cf-connecting-ip": "0.0.0.0", "x-real-ip": "0.0.0.0", "x-forwarded-for": "0.0.0.0" }], ["Vergleich ohne Überschreiben", {}]]) {
    try {
      const r = await fetch(url, { method: "POST", body: new Uint8Array(8), headers: { "content-type": "application/octet-stream", "x-om-relay": env.OMS_RELAY_SECRET || "", "x-om-class": "read", "x-om-tag": "", ...extra } });
      const t = (await r.text()).slice(0, 160).replace(/\s+/g, " ");
      zeilen.push(name + ": Status " + r.status + " - " + (DEUTUNG[r.status] || "Unerwartet, bitte Claude schicken") + (t ? " | " + t : ""));
    } catch (e) {
      zeilen.push(name + ": NICHT ERREICHBAR - " + String((e && e.message) || e).slice(0, 200));
    }
  }
  return new Response(zeilen.join("\n") + "\n", { status: 200, headers: { ...cors, "content-type": "text/plain; charset=utf-8" } });
}

// IPv6: Ein Anschluss hat Milliarden Adressen. Gezählt wird darum der ganze Anschluss (/64), bei IPv4 die Adresse.
function anschluss(ip) {
  if (!ip.includes(":")) return ip;
  const v4 = ip.match(/(\d+\.\d+\.\d+\.\d+)$/); if (v4 && /^::(ffff:)?/i.test(ip)) return v4[1];
  const [a, b] = ip.toLowerCase().split("::"), l = a ? a.split(":") : [], r = b ? b.split(":") : [];
  const g = ip.includes("::") ? [...l, ...Array(Math.max(0, 8 - l.length - r.length)).fill("0"), ...r] : l;
  return g.slice(0, 4).map(x => parseInt(x || "0", 16).toString(16)).join(":") + "::/64";
}
export default {
  async fetch(req, env) {
    const herkunft = req.headers.get("origin") || "";
    const cors = { "Access-Control-Allow-Origin": env.OMS_APP_ORIGIN, "Vary": "Origin", "Cache-Control": "no-store" };
    const antwort = (status, text, extra) => new Response(text ?? null, { status, headers: { ...cors, ...(extra || {}) } });
    const pfad = new URL(req.url).pathname;
    // Prüfseite für den Betreiber: https://<worker>/pruefen im Browser öffnen. Zeigt nur Status-Zahlen, keine Geheimnisse.
    if (req.method === "GET" && pfad === "/pruefen") return pruefen(req, env, cors);
    if (!env.OMS_GATEWAY_URL || !env.OMS_RELAY_SECRET || !env.OMS_TAG_SECRET || !env.OMS_APP_ORIGIN) return antwort(500, "Nicht eingerichtet");
    const m = pfad.match(/^\/r\/([a-z]+)$/);
    if (req.method === "OPTIONS") return antwort(204, null, { "Access-Control-Allow-Methods": "POST", "Access-Control-Allow-Headers": "content-type", "Access-Control-Max-Age": "7200" });
    if (req.method !== "POST" || !m || !GRUPPEN[m[1]]) return antwort(404, "Nicht gefunden");
    if (herkunft && herkunft !== env.OMS_APP_ORIGIN) return antwort(403, "Falsche Herkunft");
    const gruppe = m[1], [grenze, mitPruefwert] = GRUPPEN[gruppe];
    const ip = req.headers.get("cf-connecting-ip") || "";

    // Grenze pro Adresse, nur im Arbeitsspeicher und jede Minute neu. Gezählt wird ein Prüfwert, nicht die IP.
    const jetzt = Math.floor(Date.now() / 60000);
    if (jetzt !== minute || zaehler.size > 20000) { minute = jetzt; zaehler = new Map() }
    const zk = (await hmac(env.OMS_TAG_SECRET, "zaehler|" + jetzt + "|" + gruppe + "|" + anschluss(ip))).slice(0, 32);
    const n = (zaehler.get(zk) || 0) + 1; zaehler.set(zk, n);
    if (n > grenze) return antwort(429, "Zu viele Anfragen");

    if (Number(req.headers.get("content-length") || 0) > MAX(gruppe)) return antwort(413, "Zu groß");
    const body = await req.arrayBuffer();
    if (body.byteLength < 55 || body.byteLength > MAX(gruppe)) return antwort(400, "Ungültig");

    // Für Anmeldung, neue IDs, Schlüssel-Abruf und PIN: ein Prüfwert, der stündlich wechselt.
    // Server B kann daraus die IP nicht berechnen. Umschläge abgeben und Lesen bekommen keinen.
    const tag = mitPruefwert ? (await hmac(env.OMS_TAG_SECRET, "server-b|" + Math.floor(Date.now() / 3600000) + "|" + gruppe + "|" + anschluss(ip))).slice(0, 48) : "";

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
