// Nur für die Prüfungen: startet vermittler.js (Server A) lokal in Deno statt bei Cloudflare.
// Cloudflare trägt die Adresse des Handys in "cf-connecting-ip" ein; hier setzen die Prüfungen sie selbst.
import worker from "./vermittler.js";
const env = JSON.parse(Deno.env.get("OMS_RELAY_ENV"));
Deno.serve({ port: Number(Deno.env.get("OMS_RELAY_PORT")), hostname: "127.0.0.1", onListen() {} }, req => worker.fetch(req, env));
