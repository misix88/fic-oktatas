const P = "/fic"; const T = "fic-terkep.pages.dev"; const MAX = 200000; const KEEP = 60; const HIST = 20;
const J = (o, s) => new Response(JSON.stringify(o), { status: s || 200, headers: { "content-type": "application/json", "cache-control": "no-store", "x-robots-tag": "noindex, nofollow" } });
const meta = (s) => ({ rev: s.rev, by: s.by || "", at: s.at || 0, note: s.note || "" });
const SC_KEEP = 40; const TOPICS = ["nb", "as", "map", "sera", "town", "river", "geo", "fq", "all", "ti"];
/* Adminkód-ellenőrzés zárolással: IP-nként 8 hibás próbálkozás / 10 perc, összesen 40 hibás próbálkozás / óra után minden admin-művelet 1 órára zárol. */
async function admCheck(req, env, code) {
  if (!env.ADMIN_CODE || !env.FIC_KV) { return false; }
  const c = code != null ? code : (req.headers.get("x-admin") || ""); if (!c) { return false; }
  const ip = req.headers.get("cf-connecting-ip") || "x", ak = "adm:" + ip, gk = "admg:" + new Date().toISOString().slice(0, 13);
  const [ci, cg] = await Promise.all([env.FIC_KV.get(ak), env.FIC_KV.get(gk)]); const ni = parseInt(ci || "0", 10), ng = parseInt(cg || "0", 10);
  if (ni >= 8 || ng >= 40) { return "locked"; }
  const good = c.length === env.ADMIN_CODE.length && [...c].reduce((a, ch, i) => a | (ch.charCodeAt(0) ^ env.ADMIN_CODE.charCodeAt(i)), 0) === 0;
  if (good) { return true; }
  await Promise.all([env.FIC_KV.put(ak, String(ni + 1), { expirationTtl: 600 }), env.FIC_KV.put(gk, String(ng + 1), { expirationTtl: 3900 })]);
  return false;
}
const clean = (v, n) => String(v == null ? "" : v).replace(/[\u0000-\u001f<>"'`&\\]/g, "").trim().slice(0, n);
const key = (n) => "h:" + String(n).padStart(6, "0");
async function api(req, env, sub, u, ctx) {
  if (sub === "/api/acimg" && req.method === "GET") {
    const r = (u.searchParams.get("r") || "").toUpperCase();
    if (!/^HA-[A-Z0-9]{3,4}$/.test(r)) { return J({ error: "reg" }, 400); }
    try {
      const x = await fetch("https://airport-data.com/api/ac_thumb.json?r=" + encodeURIComponent(r) + "&n=3", { headers: { "user-agent": "Mozilla/5.0 (compatible; FIC-terkep)", accept: "application/json" }, cf: { cacheTtl: 86400, cacheEverything: true } });
      const t = await x.text(); let j = null; try { j = JSON.parse(t); } catch (e) {}
      if (!j) { return new Response(JSON.stringify({ error: "upstream", status: x.status }), { status: 502, headers: { "content-type": "application/json", "cache-control": "no-store" } }); }
      const d = (Array.isArray(j.data) ? j.data : []).slice(0, 3).map((z) => ({ image: String(z.image || ""), link: String(z.link || ""), photographer: String(z.photographer || "") })).filter((z) => /^https:\/\/([a-z0-9-]+\.)?airport-data\.com\//.test(z.image));
      return new Response(JSON.stringify({ data: d }), { headers: { "content-type": "application/json", "cache-control": "public, max-age=86400" } });
    } catch (e) { return J({ error: "fetch" }, 502); }
  }
  if (sub === "/api/traffic" && req.method === "GET") { return trafficApi(env, u); }
  if (sub === "/api/wx" && req.method === "GET") { return wxApi(u); }
  if (sub === "/api/airac" && req.method === "GET") { return airacApi(env, ctx, u); }
  if (sub === "/api/build" && req.method === "GET") { const v = env.CF_VERSION_METADATA || {}; return J({ id: v.id || null, tag: v.tag || null, at: v.timestamp || null, assets: !!env.ASSETS }); }
  if (!env.FIC_KV) { return J({ error: "no_kv" }, 500); }
  const m = req.method;
  if (m !== "GET") {
    const o = req.headers.get("origin");
    if (o && o !== u.origin) { return J({ error: "origin" }, 403); }
    if (req.headers.get("x-fic") !== "1") { return J({ error: "header" }, 403); }
  }
  if (sub === "/api/admin" && m === "POST") {
    if (!env.ADMIN_CODE) { return J({ error: "no_admin_code" }, 501); }
    let b; try { b = await req.json(); } catch (e) { return J({ error: "json" }, 400); }
    const g = await admCheck(req, env, String((b && b.code) || ""));
    if (g === "locked") { return J({ error: "locked" }, 429); }
    return g === true ? J({ ok: true }) : J({ ok: false }, 401);
  }
  if (sub === "/api/review" && m === "GET") {
    const all = (await env.FIC_KV.get("review", { type: "json" })) || { items: {} };
    const adm = req.headers.get("x-admin") ? (await admCheck(req, env)) === true : false;
    const items = {}; Object.keys(all.items || {}).forEach((k) => { const v = all.items[k]; items[k] = adm ? v : { st: v.st, at: v.at }; });
    return J({ items: items, adm: adm });
  }
  if (sub === "/api/review" && m === "POST") {
    if ((await admCheck(req, env)) !== true) { return J({ error: "admin" }, 401); }
    let b; try { b = await req.json(); } catch (e) { return J({ error: "json" }, 400); }
    const k = String((b && b.k) || ""), st = String((b && b.st) || "");
    if (!/^(pt|as|ap|topic):[^\u0000-\u001f<>"'`]{1,80}$/.test(k) || ["ok", "err", "note", "clear"].indexOf(st) < 0) { return J({ error: "shape" }, 400); }
    const all = (await env.FIC_KV.get("review", { type: "json" })) || { items: {} }; all.items = all.items || {};
    const prev = all.items[k];
    if (st === "clear") { delete all.items[k]; }
    else {
      const hist = prev ? (prev.hist || []).concat([{ st: prev.st, by: prev.by, at: prev.at, note: prev.note }]).slice(-9) : [];
      all.items[k] = { st: st, by: clean(b.by, 40) || "Névtelen", note: String((b && b.note) || "").replace(/[\u0000-\u0008\u000b-\u001f<>]/g, "").trim().slice(0, 500), at: Date.now(), hist: hist };
    }
    await env.FIC_KV.put("review", JSON.stringify(all));
    return J({ items: all.items, adm: true });
  }
  if (sub === "/api/scores" && m === "GET") { const s = await env.FIC_KV.get("scores", { type: "json" }); return J(s || {}); }
  if (sub === "/api/scores" && m === "POST") {
    let b; try { b = await req.json(); } catch (e) { return J({ error: "json" }, 400); }
    const t = String((b && b.topic) || ""); const n = clean(b && b.name, 20) || "Névtelen"; const tot = parseInt(b && b.total, 10); const sc = parseFloat(b && b.score);
    if (!TOPICS.includes(t) || !(tot >= 5 && tot <= 50) || !(sc >= 0 && sc <= tot)) { return J({ error: "shape" }, 400); }
    const all = (await env.FIC_KV.get("scores", { type: "json" })) || {}; const arr = all[t] || [];
    arr.push({ n: n, s: Math.round(sc * 10) / 10, t: tot, p: Math.round(sc / tot * 100), at: Date.now() });
    arr.sort((a, z) => z.p - a.p || z.t - a.t || a.at - z.at); all[t] = arr.slice(0, SC_KEEP);
    await env.FIC_KV.put("scores", JSON.stringify(all)); return J(all);
  }
  if (sub === "/api/scores" && m === "DELETE") {
    if ((await admCheck(req, env)) !== true) { return J({ error: "admin" }, 401); }
    const t = u.searchParams.get("topic"); const all = (await env.FIC_KV.get("scores", { type: "json" })) || {};
    if (t === "*") { await env.FIC_KV.put("scores", "{}"); return J({}); }
    if (t && all[t]) { const i = parseInt(u.searchParams.get("i"), 10); if (i >= 0) { all[t].splice(i, 1); } else { delete all[t]; } }
    await env.FIC_KV.put("scores", JSON.stringify(all)); return J(all);
  }
  if (sub === "/api/state" && m === "GET") { const s = (await env.FIC_KV.get("state", { type: "json" })) || { rev: 0 }; return J(Object.assign({}, s, { adm: !!env.ADMIN_CODE })); }
  if (sub === "/api/state" && m === "PUT") {
    if (env.ADMIN_CODE && (await admCheck(req, env)) !== true) { return J({ error: "admin" }, 401); }
    const txt = await req.text();
    if (txt.length > MAX) { return J({ error: "too_big" }, 413); }
    let b;
    try { b = JSON.parse(txt); } catch (e) { return J({ error: "json" }, 400); }
    if (!b || typeof b.json !== "string" || typeof b.layout !== "string") { return J({ error: "shape" }, 400); }
    try { JSON.parse(b.json); JSON.parse(b.layout); } catch (e) { return J({ error: "shape" }, 400); }
    const cur = (await env.FIC_KV.get("state", { type: "json" })) || { rev: 0 };
    if (!b.force && b.base !== cur.rev) { return J({ error: "conflict", current: meta(cur) }, 409); }
    const n = { rev: cur.rev + 1, json: b.json, layout: b.layout, by: String(b.by || "").slice(0, 40), at: Date.now(), note: String(b.note || "").slice(0, 120) };
    await env.FIC_KV.put(key(n.rev), JSON.stringify(n));
    await env.FIC_KV.put("state", JSON.stringify(n));
    const l = await env.FIC_KV.list({ prefix: "h:" });
    const ks = l.keys.map((k) => k.name).sort();
    for (let i = 0; i < ks.length - KEEP; i++) { await env.FIC_KV.delete(ks[i]); }
    return J(n);
  }
  if (sub === "/api/history" && m === "GET") {
    const l = await env.FIC_KV.list({ prefix: "h:" });
    const ks = l.keys.map((k) => k.name).sort().slice(-HIST).reverse();
    const out = [];
    for (const k of ks) { const s = await env.FIC_KV.get(k, { type: "json" }); if (s) { out.push(meta(s)); } }
    return J(out);
  }
  if (sub === "/api/version" && m === "GET") {
    const n = parseInt(u.searchParams.get("rev"), 10);
    if (!(n > 0)) { return J({ error: "rev" }, 400); }
    const s = await env.FIC_KV.get(key(n), { type: "json" });
    return s ? J(s) : J({ error: "none" }, 404);
  }
  return J({ error: "not_found" }, 404);
}
export default {
  async scheduled(ev, env, ctx) { ctx.waitUntil(airacCheck(env).catch(() => {})); },
  async fetch(request, env, ctx) {
    const u = new URL(request.url);
    if (u.pathname === P) { return Response.redirect(u.origin + P + "/", 301); }
    if (!u.pathname.startsWith(P + "/")) { return fetch(request); }
    const sub = u.pathname.slice(P.length);
    if (sub.startsWith("/api/")) { return api(request, env, sub, u, ctx); }
    const t = new URL(request.url); t.pathname = sub || "/";
    let r;
    if (env.ASSETS) { r = await env.ASSETS.fetch(new Request(t.toString(), request)); }
    else { t.hostname = T; t.protocol = "https:"; t.port = ""; r = await fetch(new Request(t.toString(), request)); }
    const o = new Response(r.body, r);
    const loc = o.headers.get("Location"); if (loc && loc.startsWith("/") && !loc.startsWith(P + "/")) { o.headers.set("Location", P + loc); }
    o.headers.set("X-Robots-Tag", "noindex, nofollow");
    o.headers.set("Cache-Control", "private, max-age=300");
    return o;
  },
};

/*TRF*/
const TR_LAT = 47.2, TR_LON = 19.5, TR_NM = 190, TR_KM = 340;
/* A FlyItalyADSB csak kulccsal kérdezhető: a FLYITALY_KEY titkot a Cloudflare-felületen kell megadni (Settings → Variables and Secrets).
   Ha nincs megadva, a kulcs nélküli nyilvános források maradnak, ezek viszont gyakran elutasítják a Cloudflare közös IP-címeit. */
const FIA_URL = "https://api.flyitalyadsb.com/api/aircraft/v2/point/" + TR_LAT + "/" + TR_LON + "/" + TR_NM;
const ADSB_SRC = [
  ["adsb.lol", "https://api.adsb.lol/v2/lat/" + TR_LAT + "/lon/" + TR_LON + "/dist/" + TR_NM],
  ["adsb.fi", "https://opendata.adsb.fi/api/v2/lat/" + TR_LAT + "/lon/" + TR_LON + "/dist/" + TR_NM]
];
function adsbSources(env) {
  const k = env && typeof env.FLYITALY_KEY === "string" ? env.FLYITALY_KEY.trim() : "";
  return (k ? [["FlyItalyADSB", FIA_URL, { "x-api-key": k }]] : []).concat(ADSB_SRC);
}
function trNum(v) { return typeof v === "number" && isFinite(v) ? v : null; }
function normAdsb(j) {
  const out = []; const now = Date.now();
  (j && Array.isArray(j.ac) ? j.ac : []).forEach((a) => {
    const lat = trNum(a.lat), lon = trNum(a.lon); if (lat == null || lon == null) { return; }
    const gnd = a.alt_baro === "ground"; const alt = gnd ? 0 : trNum(a.alt_baro); if (alt == null && !gnd) { return; }
    if (alt != null && alt > 30000) { return; }
    const fl = a.dbFlags | 0, priv = !!(fl & 12);
    out.push({ id: String(a.hex || "").toLowerCase(), cs: priv ? "" : String(a.flight || "").trim().slice(0, 8), reg: priv ? "" : String(a.r || "").slice(0, 10), ty: String(a.t || "").slice(0, 5), lat: Math.round(lat * 1e5) / 1e5, lon: Math.round(lon * 1e5) / 1e5, alt: alt, gnd: gnd, ag: trNum(a.alt_geom), gs: trNum(a.gs), trk: trNum(a.track), vs: trNum(a.baro_rate), sq: String(a.squawk || ""), age: trNum(a.seen_pos) == null ? 0 : a.seen_pos, mil: !!(fl & 1), cat: String(a.category || "") });
  });
  return out;
}
function coolSec(r) {
  if (r.status === 401 || r.status === 403) { return 600; }
  if (r.status !== 429) { return 0; }
  const ra = parseInt((r.headers && r.headers.get("retry-after")) || "", 10); return ra > 0 ? Math.min(3600, Math.max(20, ra)) : 20;
}
/* Régebbi adat visszaadásakor a helyzetek kora az eltelt idővel nő, hogy a térkép ne mutassa frissnek. */
function staleAdsb(o, err) { const d = Math.max(0, (Date.now() - (o.t || Date.now())) / 1000); (o.list || []).forEach((a) => { a.age = (a.age || 0) + d; }); o.stale = true; o.err = err; return o; }
async function getAdsb(env) {
  const cache = typeof caches !== "undefined" ? caches.default : null, ck = new Request("https://fic.cache/traffic/adsb");
  if (cache) { const h = await cache.match(ck); if (h) { return await h.json(); } }
  /* Tartalék források (adsb.lol, adsb.fi): a 429 átmeneti (terheléstől függ), ezért a Retry-After szerint, annak híján 20 s múlva újra
     próbáljuk; a 401/403 elutasítás, ott 10 percig nem kérdezünk. Teljes hiba után 15 s-ig a legutóbbi (legfeljebb 150 s-os) adat megy ki. */
  const failK = new Request("https://fic.cache/traffic/adsb-fail");
  if (cache && await cache.match(failK)) { const lg = await cache.match(new Request("https://fic.cache/traffic/adsb-last")); const fj = await (await cache.match(failK)).json().catch(() => ({})); if (lg) { return staleAdsb(await lg.json(), fj.err || "források szünetelnek"); } return { src: "", list: [], t: Date.now(), err: fj.err || "források szünetelnek" }; }
  let last = "", errs = [];
  for (const [name, url, extra] of adsbSources(env)) {
    const coolK = new Request("https://fic.cache/traffic/cool/" + name);
    if (cache && await cache.match(coolK)) { errs.push(name + " szünetel"); continue; }
    try {
      const r = await fetch(url, { headers: { "user-agent": "FIC-terkep/1.0 (+training use)", accept: "application/json", ...(extra || {}) } });
      if (!r.ok) { last = name + " " + r.status; errs.push(last); const cs = coolSec(r); if (cache && cs) { await cache.put(coolK, new Response("1", { headers: { "cache-control": "max-age=" + cs } })); } continue; }
      const j = await r.json(); if (!j || !Array.isArray(j.ac)) { last = name + " format"; errs.push(last); continue; }
      const res = { src: name, list: normAdsb(j), t: Date.now() };
      if (!res.list.length) { last = name + " üres"; errs.push(last); continue; }
      if (cache) { await cache.put(ck, new Response(JSON.stringify(res), { headers: { "cache-control": "max-age=12" } })); await cache.put(new Request("https://fic.cache/traffic/adsb-last"), new Response(JSON.stringify(res), { headers: { "cache-control": "max-age=150" } })); }
      return res;
    } catch (e) { last = name + " " + (e && e.message ? e.message : "hiba"); errs.push(last); }
  }
  if (cache) { await cache.put(failK, new Response(JSON.stringify({ err: errs.join(", ") }), { headers: { "cache-control": "max-age=15" } })); const lg = await cache.match(new Request("https://fic.cache/traffic/adsb-last")); if (lg) { return staleAdsb(await lg.json(), errs.join(", ") || "nincs forrás"); } }
  return { src: "", list: [], t: Date.now(), err: errs.join(", ") || "nincs forrás" };
}
function aprsDeg(d, m, hemi, x) { let v = +d + (+m + (x || 0)) / 60; if (hemi === "S" || hemi === "W") { v = -v; } return v; }
function parseAprs(line, nowMs) {
  const m = /^([^>]+)>[^:]*:\/(\d{2})(\d{2})(\d{2})h(\d{2})(\d{2}\.\d+)([NS])[\/\\](\d{3})(\d{2}\.\d+)([EW]).(\d{3})\/(\d{3})\/A=(-?\d+)(.*)$/.exec(line);
  if (!m) { return null; }
  const rest = m[14], idm = /\bid([0-9A-Fa-f]{2})([0-9A-Fa-f]{6})/.exec(rest); if (!idm) { return null; }
  const fl = parseInt(idm[1], 16); if (fl & 0xC0) { return null; } /* stealth / no-track: nem jelenítjük meg */
  const pe = /!W(\d)(\d)!/.exec(rest); const dl = pe ? +pe[1] / 1000 : 0, dn = pe ? +pe[2] / 1000 : 0;
  const lat = aprsDeg(m[5], m[6], m[7], dl), lon = aprsDeg(m[8], m[9], m[10], dn);
  const vm = /([+-]\d+)fpm/.exec(rest), now = new Date(nowMs); let ts = Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate(), +m[2], +m[3], +m[4]); if (ts - nowMs > 3600e3) { ts -= 86400e3; }
  return { id: "o" + idm[2].toLowerCase(), ty: (fl >> 2) & 15, lat: Math.round(lat * 1e5) / 1e5, lon: Math.round(lon * 1e5) / 1e5, alt: Math.round(+m[13]), gs: +m[12], trk: +m[11], vs: vm ? +vm[1] : null, age: Math.max(0, Math.round((nowMs - ts) / 1000)) };
}
async function getOgn(env) {
  const cache = typeof caches !== "undefined" ? caches.default : null, ck = new Request("https://fic.cache/traffic/ogn");
  if (cache) { const h = await cache.match(ck); if (h) { return await h.json(); } }
  try {
    const conn = env && env.__connect ? env.__connect : (await import("cloudflare:sockets")).connect;
    const sock = conn({ hostname: "aprs.glidernet.org", port: 14580 });
    const w = sock.writable.getWriter(); await w.write(new TextEncoder().encode("user FICMAP pass -1 vers FICterkep 1.0 filter r/" + TR_LAT + "/" + TR_LON + "/" + TR_KM + "\r\n"));
    const rd = sock.readable.getReader(), dec = new TextDecoder(); let buf = "", end = Date.now() + 4500;
    while (Date.now() < end && buf.length < 600000) {
      const r = await Promise.race([rd.read(), new Promise((res) => setTimeout(() => res({ done: true }), Math.max(50, end - Date.now())))]);
      if (r.done) { break; } buf += dec.decode(r.value, { stream: true });
    }
    try { await sock.close(); } catch (e) {}
    const nowMs = Date.now(), map = {};
    buf.split(/\r?\n/).forEach((ln) => { if (!ln || ln[0] === "#") { return; } const p = parseAprs(ln, nowMs); if (p && p.age <= 180) { const o = map[p.id]; if (!o || p.age < o.age) { map[p.id] = p; } } });
    const res = { src: "OGN", list: Object.keys(map).map((k) => map[k]), t: nowMs };
    if (cache && res.list.length) { await cache.put(ck, new Response(JSON.stringify(res), { headers: { "cache-control": "max-age=12" } })); await cache.put(new Request("https://fic.cache/traffic/ogn-last"), new Response(JSON.stringify(res), { headers: { "cache-control": "max-age=150" } })); }
    if (!res.list.length && cache) { const lg = await cache.match(new Request("https://fic.cache/traffic/ogn-last")); if (lg) { const o = await lg.json(); o.stale = true; return o; } }
    return res;
  } catch (e) { if (cache) { const lg = await cache.match(new Request("https://fic.cache/traffic/ogn-last")); if (lg) { const o = await lg.json(); o.stale = true; o.err = e && e.message ? e.message : "hiba"; return o; } } return { src: "OGN", list: [], t: Date.now(), err: e && e.message ? e.message : "hiba" }; }
}
async function trafficApi(env, u) {
  const want = (u.searchParams.get("s") || "adsb,ogn").split(",");
  const [a, o] = await Promise.all([want.indexOf("adsb") >= 0 ? getAdsb(env) : null, want.indexOf("ogn") >= 0 ? getOgn(env) : null]);
  const hex = {}; if (a) { a.list.forEach((x) => { hex[x.id] = 1; }); }
  const body = { now: Date.now(), adsb: a ? a.list : [], ogn: o ? o.list : [], src: { adsb: a ? a.src : null, ogn: o ? o.src : null }, err: { adsb: a && a.err || null, ogn: o && o.err || null }, info: "Nem hivatalos, késleltetett, hiányos adat – műveleti célra nem használható. ADS-B: FlyItalyADSB (flyitalyadsb.com, CC BY-SA 4.0) / adsb.lol (ODbL) / adsb.fi. FLARM: Open Glider Network (ODbL)." };
  return new Response(JSON.stringify(body), { headers: { "content-type": "application/json", "cache-control": "no-store", "x-robots-tag": "noindex, nofollow" } });
}
/*ENDTRF*/

/*WX*/
async function wxApi(u) {
  const ids = (u.searchParams.get("ids") || "").toUpperCase();
  if (!/^[A-Z]{4}(,[A-Z]{4}){0,19}$/.test(ids)) { return J({ error: "ids" }, 400); }
  const get = async (kind) => {
    try {
      const r = await fetch("https://aviationweather.gov/api/data/" + kind + "?ids=" + ids + "&format=json" + (kind === "metar" ? "&hours=3" : ""), { headers: { "user-agent": "FIC-terkep/1.0 (training use)", accept: "application/json" }, cf: { cacheTtl: 120, cacheEverything: true } });
      if (!r.ok) { return { err: kind + " " + r.status, list: [] }; }
      const t = await r.text(); let j = []; try { j = t ? JSON.parse(t) : []; } catch (e) { return { err: kind + " format", list: [] }; }
      return { list: Array.isArray(j) ? j : [] };
    } catch (e) { return { err: kind + " fetch", list: [] }; }
  };
  const [m, t] = await Promise.all([get("metar"), get("taf")]);
  const metar = {}; m.list.forEach((x) => { const k = x.icaoId; if (k && (!metar[k] || x.obsTime > metar[k].obsTime)) { metar[k] = { raw: x.rawOb || "", t: x.obsTime || 0, cat: x.fltCat || "", wdir: x.wdir, wspd: x.wspd, wgst: x.wgst, visib: x.visib, temp: x.temp, dewp: x.dewp, altim: x.altim, elev: x.elev }; } });
  const taf = {}; t.list.forEach((x) => { const k = x.icaoId; if (k && (!taf[k] || x.issueTime > taf[k].issue)) { taf[k] = { raw: x.rawTAF || "", issue: x.issueTime || 0 }; } });
  return new Response(JSON.stringify({ now: Date.now(), metar: metar, taf: taf, err: [m.err, t.err].filter(Boolean), src: "aviationweather.gov (NOAA) – tájékoztató jellegű, nem hivatalos repülésmeteorológiai tájékoztatás" }), { headers: { "content-type": "application/json", "cache-control": "public, max-age=60", "access-control-allow-origin": "*", "x-robots-tag": "noindex, nofollow" } });
}
/*ENDWX*/

/*AIRAC*/
/* A térkép adatainak AIRAC-kiadása. Új adatkiadás telepítésekor ezt ÉS az index.html DSTAT.airac értékét is át kell írni. */
const AIRAC0 = "2026-11-26";
const AIP = "https://ais.hungarocontrol.hu/aip/";
const AIP_PAGES = ["LH-ENR-2.1", "LH-ENR-2.2", "LH-ENR-4.4.1", "LH-ENR-5.1", "LH-ENR-5.2", "LH-ENR-5.3", "LH-ENR-5.5", "LH-ENR-5.6", "LH-AD-1.3"];
const aipUrl = (d, pg) => AIP + d + "/" + d + "-AIRAC/html/eAIP/" + pg + "-en-HU.html";
function airacDates(from, n) { const out = [], t = Date.parse(from + "T00:00:00Z"); for (let i = 1; i <= n; i++) { out.push(new Date(t + i * 28 * 86400e3).toISOString().slice(0, 10)); } return out; }
function aipLines(h) {
  return h.replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/gi, " ").replace(/<\/(td|th|tr|p|div|li|h\d)>/gi, "\n").replace(/<[^>]+>/g, " ")
    .replace(/&nbsp;/g, " ").replace(/&amp;/g, "&").replace(/&#?\w+;/g, " ").replace(/\b\d{1,2} (?:JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC) \d{4}\b/g, "")
    .split("\n").map((x) => x.replace(/\s+/g, " ").trim()).filter((x) => x && x !== "Nil");
}
function enrPts(h) {
  const o = {};
  (h.match(/<tr[\s\S]*?<\/tr>/gi) || []).forEach((tr) => {
    const c = (tr.match(/<td[\s\S]*?<\/td>/gi) || []).map((td) => td.replace(/<[^>]+>/g, " ").replace(/&nbsp;/g, " ").replace(/\s+/g, " ").trim());
    if (c.length >= 2 && /^[A-Z]{5}$/.test(c[0])) { o[c[0]] = { c: c[1].replace(/\s+/g, ""), r: (c[3] || "").replace(/\s+/g, " ") }; }
  });
  return o;
}
async function getText(url) { try { const r = await fetch(url, { headers: { "user-agent": "FIC-terkep/1.0 (training use)" }, cf: { cacheTtl: 3600 } }); return r.ok ? await r.text() : null; } catch (e) { return null; } }
async function airacCheck(env) {
  const today = new Date().toISOString().slice(0, 10), pub = [];
  const ok = !!(await getText(aipUrl(AIRAC0, "LH-menu")));
  if (ok) { for (const d of airacDates(AIRAC0, 4)) { const t = await getText(aipUrl(d, "LH-menu")); if (t) { pub.push(d); } } }
  const res = { checked: Date.now(), base: AIRAC0, ok: ok, published: pub, effective: pub.filter((d) => d <= today), latest: pub.length ? pub[pub.length - 1] : null, pages: {}, pts: [] };
  if (res.latest) {
    let ours = {};
    try { const ar = env && env.ASSETS ? await env.ASSETS.fetch("https://assets.local/app_data.json") : await fetch("https://" + T + "/app_data.json"); const ad = await ar.json(); (ad.pts || []).forEach((p) => { ours[p.name] = 1; }); } catch (e) {}
    for (const pg of AIP_PAGES) {
      const [a, b] = await Promise.all([getText(aipUrl(AIRAC0, pg)), getText(aipUrl(res.latest, pg))]);
      if (a == null || b == null) { res.pages[pg] = a == null && b == null ? "nem elérhető" : (a == null ? "új oldal" : "megszűnt"); continue; }
      const A = aipLines(a), B = aipLines(b), sa = new Set(A), sb = new Set(B), add = B.filter((x) => !sa.has(x)), rem = A.filter((x) => !sb.has(x));
      if (add.length || rem.length) { res.pages[pg] = { add: add.length, rem: rem.length, ex: add.slice(0, 4).map((x) => x.slice(0, 140)) }; }
      if (pg === "LH-ENR-4.4.1") {
        const pa = enrPts(a), pb = enrPts(b);
        Object.keys(Object.assign({}, pa, pb)).forEach((k) => {
          const x = pa[k], y = pb[k];
          if (!x || !y || x.c !== y.c || x.r.replace(/\s/g, "") !== y.r.replace(/\s/g, "")) { res.pts.push({ n: k, ours: !!ours[k], old: x ? x.c + " " + x.r : null, neu: y ? y.c + " " + y.r : null, coord: !x || !y || x.c !== y.c }); }
        });
      }
    }
  }
  if (env && env.FIC_KV) { await env.FIC_KV.put("airac", JSON.stringify(res)); }
  return res;
}
async function airacApi(env, ctx, u) {
  if (!env.FIC_KV) { return J({ error: "no_kv" }, 500); }
  let s = await env.FIC_KV.get("airac", { type: "json" });
  const age = s ? Date.now() - s.checked : Infinity, force = u.searchParams.get("force") === "1" && age > 600e3;
  if (!s || s.base !== AIRAC0 || force) { s = await airacCheck(env); }
  else if (age > 12 * 3600e3 && ctx) { ctx.waitUntil(airacCheck(env).catch(() => {})); }
  return J(s);
}
/*ENDAIRAC*/
