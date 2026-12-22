// Statik dosyaları sunar. TKGM_API tanımlıysa sorguları TKGM'ye aktarır.
// TKGM kullanım koşulları (madde 3) web servislerine izinsiz erişimi yasaklar;
// bu yüzden canlı sorgu varsayılan olarak kapalıdır.
import http from "node:http";
import { readFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const PUBLIC = path.join(path.dirname(fileURLToPath(import.meta.url)), "public");
const TYPES = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".svg": "image/svg+xml",
};
const HOUR = 3600_000;
const MAX_CACHE = 2000;

class ApiError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

// Yerel adresi TKGM yoluna çevirir; yalnızca bilinen, sayısal yollar geçer.
export function route(pathname) {
  let m;
  if (pathname === "/api/iller") return { path: "idariyapi/illiste", list: true, ttl: 24 * HOUR };
  if ((m = pathname.match(/^\/api\/ilceler\/(\d{1,9})$/)))
    return { path: `idariyapi/ilceliste/${m[1]}`, list: true, ttl: 24 * HOUR };
  if ((m = pathname.match(/^\/api\/mahalleler\/(\d{1,9})$/)))
    return { path: `idariyapi/mahalleliste/${m[1]}`, list: true, ttl: 24 * HOUR };
  if ((m = pathname.match(/^\/api\/parsel\/(\d{1,9})\/(\d{1,7})\/(\d{1,7})$/)))
    return { path: `parsel/${m[1]}/${m[2]}/${m[3]}`, ttl: HOUR };
  if ((m = pathname.match(/^\/api\/konum\/(\d{2}\.\d{1,10})\/(\d{2}\.\d{1,10})$/)))
    return { path: `parsel/${m[1]}/${m[2]}`, ttl: HOUR };
  return null;
}

function bbox(geometry) {
  let b = null;
  const walk = (c) => {
    if (typeof c?.[0] === "number") {
      const [x, y] = c;
      b = b
        ? [Math.min(b[0], x), Math.min(b[1], y), Math.max(b[2], x), Math.max(b[3], y)]
        : [x, y, x, y];
    } else if (Array.isArray(c)) c.forEach(walk);
  };
  walk(geometry?.coordinates);
  return b;
}

// İdari listeyi ad, kimlik ve harita sınırına indirger.
export function slimList(data) {
  const items = Array.isArray(data) ? data : data?.features;
  if (!Array.isArray(items)) throw new ApiError(502, "TKGM beklenmeyen bir yanıt verdi.");
  // Eski API sürümleri liste yerine id'si 0 olan bir "güncelleyiniz" kaydı döndürür.
  if (items.some((f) => /güncelleyiniz/i.test((f.properties ?? f).text ?? "")))
    throw new ApiError(502, "TKGM API sürümü eskimiş; TKGM_API adresini güncelleyin.");
  return items
    .map((f) => {
      const p = f.properties ?? f;
      return { id: p.id, ad: String(p.text ?? p.ad ?? ""), bbox: bbox(f.geometry) };
    })
    .filter((i) => i.id != null && i.ad)
    .sort((a, b) => a.ad.localeCompare(b.ad, "tr"));
}

async function fetchTkgm(base, apiPath) {
  let r, data;
  try {
    r = await fetch(`${base.replace(/\/+$/, "")}/${apiPath}`, {
      headers: { Accept: "application/json" },
      signal: AbortSignal.timeout(20_000),
    });
    if (r.ok) data = await r.json();
  } catch (e) {
    console.error(`TKGM ${apiPath}: ${e.cause?.message ?? e.message}`);
    throw new ApiError(502, "TKGM servisine ulaşılamadı. Biraz sonra tekrar deneyin.");
  }
  if (r.ok) return data;
  console.error(`TKGM ${apiPath}: HTTP ${r.status}`);
  if (r.status === 429 || r.status === 403)
    throw new ApiError(429, "TKGM sorguyu reddetti; sorgu sınırına ulaşılmış olabilir. Daha sonra tekrar deneyin.");
  if (r.status === 404) throw new ApiError(404, "Kayıt bulunamadı.");
  throw new ApiError(502, "TKGM servisine ulaşılamadı. Biraz sonra tekrar deneyin.");
}

export function createServer({ api = process.env.TKGM_API } = {}) {
  const cache = new Map();

  function lookup(r) {
    const hit = cache.get(r.path);
    if (hit && hit.expires > Date.now()) return hit.promise;
    const promise = fetchTkgm(api, r.path).then((data) => {
      if (r.list) return slimList(data);
      const f = data?.type === "FeatureCollection" ? data.features?.[0] : data;
      if (!f?.geometry?.coordinates?.length) throw new ApiError(404, "Parsel bulunamadı.");
      return f;
    });
    cache.delete(r.path);
    cache.set(r.path, { promise, expires: Date.now() + r.ttl });
    if (cache.size > MAX_CACHE) cache.delete(cache.keys().next().value);
    promise.catch(() => {
      if (cache.get(r.path)?.promise === promise) cache.delete(r.path);
    });
    return promise;
  }

  return http.createServer(async (req, res) => {
    const send = (status, type, body) => {
      res.writeHead(status, {
        "Content-Type": type,
        "Cache-Control": "no-cache",
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "strict-origin-when-cross-origin",
      });
      res.end(req.method === "HEAD" ? undefined : body);
    };
    const json = (status, value) => send(status, "application/json; charset=utf-8", JSON.stringify(value));

    try {
      if (req.method !== "GET" && req.method !== "HEAD") return json(405, { hata: "Desteklenmeyen istek." });
      const pathname = decodeURIComponent(new URL(req.url, "http://localhost").pathname);
      if (pathname.startsWith("/api/")) {
        if (pathname === "/api/durum") return json(200, { canli: Boolean(api) });
        const r = route(pathname);
        if (!r) return json(400, { hata: "Geçersiz sorgu." });
        if (!api) return json(503, { hata: "Canlı sorgu kapalı." });
        return json(200, await lookup(r));
      }
      const file = path.join(PUBLIC, pathname === "/" ? "index.html" : pathname);
      if (!file.startsWith(PUBLIC + path.sep)) return send(404, "text/plain; charset=utf-8", "Bulunamadı");
      const body = await readFile(file).catch(() => null);
      if (!body) return send(404, "text/plain; charset=utf-8", "Bulunamadı");
      send(200, TYPES[path.extname(file)] ?? "application/octet-stream", body);
    } catch (e) {
      if (e instanceof ApiError) return json(e.status, { hata: e.message });
      if (e instanceof URIError || e instanceof TypeError) return json(400, { hata: "Geçersiz istek." });
      console.error(e);
      json(500, { hata: "Beklenmeyen bir hata oluştu." });
    }
  });
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const port = Number(process.env.PORT) || 3000;
  const host = process.env.HOST || "127.0.0.1";
  createServer().listen(port, host, () => console.log(`Parsel Sorgu: http://${host}:${port}`));
}
