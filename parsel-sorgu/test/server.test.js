import test from "node:test";
import assert from "node:assert/strict";
import http from "node:http";
import { createServer, route } from "../server.js";
import { distance, edges, fromGeoJson, toKml } from "../public/geo.js";

const square = { type: "Polygon", coordinates: [[[29, 40], [29.001, 40], [29.001, 40.001], [29, 40.001], [29, 40]]] };
const listen = (s) => new Promise((ok) => s.listen(0, "127.0.0.1", () => ok(`http://127.0.0.1:${s.address().port}`)));

async function setup(t, handler) {
  const calls = [];
  const up = http.createServer((q, r) => {
    calls.push(q.url);
    const [status, body] = handler(q.url);
    r.writeHead(status);
    r.end(JSON.stringify(body));
  });
  const app = createServer({ api: `${await listen(up)}/` });
  const url = await listen(app);
  t.after(() => { up.close(); app.close(); up.closeAllConnections(); app.closeAllConnections(); });
  return { url, calls };
}

test("yalnızca bilinen yollar aktarılır", () => {
  assert.equal(route("/api/parsel/12/0/5").path, "parsel/12/0/5");
  assert.equal(route("/api/konum/40.1234567/29.1234567").path, "parsel/40.1234567/29.1234567");
  assert.equal(route("/api/parsel/12/../5"), null);
  assert.equal(route("/api/baska"), null);
});

test("liste sadeleşir, Türkçe sıralanır ve önbelleğe alınır", async (t) => {
  const { url, calls } = await setup(t, () => [200, { features: [
    { properties: { id: 2, text: "Çorum" }, geometry: square },
    { properties: { id: 3, text: "Denizli" } },
    { properties: { id: 1, text: "Bursa" } },
  ] }]);
  const list = await (await fetch(`${url}/api/iller`)).json();
  assert.deepEqual(list.map((i) => i.ad), ["Bursa", "Çorum", "Denizli"]);
  assert.deepEqual(list[1].bbox, [29, 40, 29.001, 40.001]);
  await fetch(`${url}/api/iller`);
  assert.equal(calls.length, 1);
});

test("TKGM_API yoksa canlı sorgu kapalıdır", async (t) => {
  const app = createServer({ api: "" });
  const url = await listen(app);
  t.after(() => { app.close(); app.closeAllConnections(); });
  assert.deepEqual(await (await fetch(`${url}/api/durum`)).json(), { canli: false });
  assert.equal((await fetch(`${url}/api/iller`)).status, 503);
});

test("eski API sürümünün uyarısı ilçe gibi listelenmez", async (t) => {
  const { url } = await setup(t, () => [200, { features: [{ properties: { id: 0, text: "Uygulamayı güncelleyiniz!!!" } }] }]);
  assert.equal((await fetch(`${url}/api/ilceler/38`)).status, 502);
});

test("GeoJSON alan adları eşlenir, sınırsız dosya reddedilir", () => {
  const p = fromGeoJson({ type: "Feature", geometry: square, properties: { "İl": "Bursa", "İlçe": "Nilüfer", Ada: "1", ParselNo: "2", Alan: "3,5 m²" } }).properties;
  assert.deepEqual(p, { ilAd: "Bursa", ilceAd: "Nilüfer", adaNo: "1", parselNo: "2", alan: "3,5" });
  assert.throws(() => fromGeoJson({ type: "FeatureCollection", features: [] }), /bulunamadı/);
});

test("bulunamayan parsel 404, sorgu sınırı 429 döner", async (t) => {
  const { url, calls } = await setup(t, (u) => (u.includes("/9/") ? [429, {}] : [404, {}]));
  assert.equal((await fetch(`${url}/api/parsel/1/2/3`)).status, 404);
  calls.length = 0;
  assert.equal((await fetch(`${url}/api/parsel/9/2/3`)).status, 429);
  assert.equal(calls.length, 1);
});

test("public dışındaki dosyalar sunulmaz", async (t) => {
  const { url } = await setup(t, () => [404, {}]);
  assert.equal((await fetch(`${url}/`)).status, 200);
  assert.equal((await fetch(`${url}/..%2fserver.js`)).status, 404);
});

test("ölçüler ve KML", () => {
  assert.ok(Math.abs(distance([29, 40], [29, 40.001]) - 111.32) < 0.1);
  assert.equal(edges(square).length, 4);
  const kml = toKml({ geometry: square, properties: { nitelik: "Bağ & <Bahçe>" } }, "1 Ada");
  assert.match(kml, /29,40,0 29\.001,40,0/);
  assert.match(kml, /Bağ &#38; &#60;Bahçe&#62;/);
});
