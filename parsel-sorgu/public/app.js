import { edges, fmt, fromGeoJson, fromKml, toKml } from "./geo.js";

const $ = (id) => document.getElementById(id);
const L = window.L;
const il = $("il"), ilce = $("ilce"), mahalle = $("mahalle"), ada = $("ada"), parsel = $("parsel");
let current = null;
let live = false; // Sunucuda izinli bir TKGM bağlantısı tanımlı mı?

// ------------------------------------------------------------------ harita
const map = L.map("harita", { maxZoom: 21 }).setView([39, 35.3], 6);
map.attributionControl.setPrefix(false);
const street = L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 21, maxNativeZoom: 19,
  attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> katkıcıları',
});
const satellite = L.tileLayer(
  "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
  { maxZoom: 21, maxNativeZoom: 18, attribution: "Uydu: Esri, Maxar, Earthstar Geographics" },
).addTo(map);
L.control.scale({ imperial: false }).addTo(map);
const shape = L.geoJSON(null, {
  style: { color: "#ffd43b", weight: 4, fillColor: "#ffd43b", fillOpacity: 0.18 },
  interactive: false,
}).addTo(map);
const labels = L.layerGroup().addTo(map);
const pin = L.layerGroup().addTo(map);

const zoomTo = (b) => b && map.fitBounds([[b[1], b[0]], [b[3], b[2]]]);

function drawEdges() {
  labels.clearLayers();
  if (!current || $("olcu").getAttribute("aria-pressed") !== "true" || map.getZoom() < 16) return;
  for (const e of edges(current.geometry)) {
    // Ekranda çok kısa kalan kenarların etiketi üst üste biner; yakınlaşınca görünür.
    const mpp = (156543 * Math.cos((e.mid[1] * Math.PI) / 180)) / 2 ** map.getZoom();
    if (e.length / mpp < 34) continue;
    L.tooltip({ permanent: true, direction: "center", className: "edge" })
      .setLatLng([e.mid[1], e.mid[0]])
      .setContent(`${fmt(e.length)} m`)
      .addTo(labels);
  }
}
map.on("zoomend", drawEdges);

// ------------------------------------------------------------------- istek
function status(text, error = false) {
  $("durum").hidden = !text;
  $("durum").textContent = text ?? "";
  $("durum").classList.toggle("error", error);
}

async function api(path) {
  let r;
  try {
    r = await fetch(`api/${path}`);
  } catch {
    throw new Error("Sunucuya ulaşılamadı. Bağlantınızı kontrol edin.");
  }
  const data = await r.json().catch(() => null);
  if (!r.ok || !data) throw new Error(data?.hata ?? "Sorgu başarısız oldu.");
  return data;
}

// ---------------------------------------------------------- il/ilçe/mahalle
const lists = new Map();
const tokens = new Map();

function reset(select, text) {
  tokens.set(select, {}); // Süren bir yükleme varsa sonucu artık yok sayılır.
  select.replaceChildren(new Option(text, ""));
  select.disabled = true;
}

async function fill(select, path) {
  reset(select, "Yükleniyor…");
  const token = tokens.get(select);
  try {
    const items = await api(path);
    if (tokens.get(select) !== token) return;
    lists.set(select, items);
    select.replaceChildren(new Option("Seçin", ""), ...items.map((i) => new Option(i.ad, i.id)));
    select.disabled = false;
  } catch (e) {
    if (tokens.get(select) !== token) return;
    reset(select, "Yüklenemedi");
    status(`Liste alınamadı: ${e.message}`, true);
  }
}
const chosen = (select) => lists.get(select)?.find((i) => String(i.id) === select.value);

il.onchange = () => {
  reset(mahalle, "Önce ilçe seçin");
  if (!il.value) return reset(ilce, "Önce il seçin");
  zoomTo(chosen(il)?.bbox);
  return fill(ilce, `ilceler/${il.value}`);
};
ilce.onchange = () => {
  if (!ilce.value) return reset(mahalle, "Önce ilçe seçin");
  zoomTo(chosen(ilce)?.bbox);
  return fill(mahalle, `mahalleler/${ilce.value}`);
};
mahalle.onchange = () => zoomTo(chosen(mahalle)?.bbox);

// ------------------------------------------------------------------- sorgu
let queryNo = 0;

async function query(path) {
  const no = ++queryNo;
  $("sorgula").disabled = true;
  status("Sorgulanıyor…");
  try {
    const feature = await api(path);
    if (no === queryNo) show(feature);
  } catch (e) {
    if (no !== queryNo) return;
    clearResult();
    status(e.message, true);
  } finally {
    if (no === queryNo) $("sorgula").disabled = false;
  }
}

function clearResult() {
  current = null;
  shape.clearLayers();
  labels.clearLayers();
  $("sonuc").hidden = true;
}

const title = (p) => (p.parselNo ? `${p.adaNo || 0} Ada ${p.parselNo} Parsel` : "Parsel");
const place = (p) => [p.mahalleAd, p.ilceAd, p.ilAd].filter(Boolean).join(", ");
const keyOf = (p) => (p.mahalleId && p.parselNo ? `${p.mahalleId}/${p.adaNo || 0}/${p.parselNo}` : null);

function show(feature) {
  current = feature;
  const p = feature.properties ?? {};
  status("");
  shape.clearLayers().addData(feature);
  pin.clearLayers();
  map.fitBounds(shape.getBounds(), { padding: [50, 50], maxZoom: 20 });
  drawEdges();

  $("baslik").textContent = title(p);
  $("yer").textContent = place(p);
  const c = shape.getBounds().getCenter();
  const perimeter = edges(feature.geometry).reduce((s, e) => s + e.length, 0);
  const rows = [
    ["Tapu alanı", p.alan && `${typeof p.alan === "number" ? fmt(p.alan) : p.alan} m²`],
    ["Çevre (yaklaşık)", `${fmt(perimeter)} m`],
    ["Nitelik", p.nitelik],
    ["Mevkii", p.mevkii],
    ["Pafta", p.pafta],
    ["Zemin tipi", p.zeminKmdurum],
    ["Konum", `${c.lat.toFixed(6)}, ${c.lng.toFixed(6)}`],
  ];
  $("bilgi").replaceChildren(
    ...rows.filter(([, v]) => v && v !== "-").flatMap(([k, v]) => {
      const dt = document.createElement("dt"), dd = document.createElement("dd");
      dt.textContent = k;
      dd.textContent = v;
      return [dt, dd];
    }),
  );
  $("yol").href = `https://www.google.com/maps/dir/?api=1&destination=${c.lat.toFixed(6)},${c.lng.toFixed(6)}`;
  $("sonuc").hidden = false;
  if (matchMedia("(max-width: 760px)").matches) $("sonuc").scrollIntoView({ block: "start" });

  const key = keyOf(p);
  $("kopyala").hidden = !key || !live;
  if (!live) return;
  history.replaceState(null, "", key ? `#${key}` : location.pathname);
  if (key) remember({ key, baslik: title(p), yer: place(p) });
}

$("form").onsubmit = (e) => {
  e.preventDefault();
  query(`parsel/${mahalle.value}/${ada.value || 0}/${parsel.value}`);
};

function queryPoint(lat, lng) {
  if (lat < 35 || lat > 43 || lng < 25 || lng > 46) return status("Seçilen nokta Türkiye dışında.", true);
  pin.clearLayers();
  L.circleMarker([lat, lng], { radius: 7, color: "#fff", fillColor: "#d6336c", fillOpacity: 1, interactive: false }).addTo(pin);
  if (live) return query(`konum/${lat.toFixed(7)}/${lng.toFixed(7)}`);
  const a = document.createElement("a");
  a.href = `https://parselsorgu.tkgm.gov.tr/ara/cografi/${lat.toFixed(7)}/${lng.toFixed(7)}`;
  a.target = "_blank";
  a.rel = "noopener";
  a.textContent = "Bu noktadaki parseli TKGM'de aç";
  status("");
  $("durum").hidden = false;
  $("durum").replaceChildren(a);
}
map.on("click", (e) => {
  // Uzak görünümde isabetli seçim yapılamaz; boşuna TKGM sorgusu harcanmaz.
  if (map.getZoom() < 14) {
    map.setView(e.latlng, Math.min(map.getZoom() + 3, 15));
    return status("Parsel seçmek için biraz daha yakınlaşın.");
  }
  queryPoint(e.latlng.lat, e.latlng.lng);
});

// ----------------------------------------------------------------- düğmeler
$("katman").onclick = (e) => {
  const toStreet = map.hasLayer(satellite);
  map.removeLayer(toStreet ? satellite : street).addLayer(toStreet ? street : satellite);
  e.target.textContent = toStreet ? "Uydu görüntüsü" : "Sokak haritası";
};
$("olcu").onclick = (e) => {
  e.target.setAttribute("aria-pressed", String(e.target.getAttribute("aria-pressed") !== "true"));
  drawEdges();
};
$("konum").onclick = () => {
  if (!navigator.geolocation) return status("Tarayıcınız konum özelliğini desteklemiyor.", true);
  status("Konumunuz alınıyor…");
  navigator.geolocation.getCurrentPosition(
    ({ coords }) => {
      map.setView([coords.latitude, coords.longitude], 18);
      queryPoint(coords.latitude, coords.longitude);
    },
    () => status("Konum alınamadı. Tarayıcının konum iznini kontrol edin.", true),
    { enableHighAccuracy: true, timeout: 15000 },
  );
};
$("kopyala").onclick = async () => {
  try {
    await navigator.clipboard.writeText(location.href);
    status("Bağlantı kopyalandı.");
  } catch {
    status("Kopyalanamadı. Adres çubuğundaki bağlantıyı kullanabilirsiniz.", true);
  }
};
function download(ext, type, content) {
  const p = current.properties ?? {};
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([content], { type }));
  a.download = `parsel-${p.adaNo || 0}-${p.parselNo ?? ""}.${ext}`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
$("kml").onclick = () =>
  download("kml", "application/vnd.google-earth.kml+xml", toKml(current, title(current.properties ?? {})));
$("geojson").onclick = () => download("geojson", "application/geo+json", JSON.stringify(current, null, 2));

// ------------------------------------------------------------------- dosya
async function openFile(file) {
  if (!file) return;
  try {
    const text = await file.text();
    let feature;
    if (text.trimStart().startsWith("{")) {
      feature = fromGeoJson(JSON.parse(text));
    } else {
      const doc = new DOMParser().parseFromString(text, "application/xml");
      if (doc.querySelector("parsererror")) throw new Error("Dosya okunamadı. KML veya GeoJSON seçin.");
      feature = fromKml(doc);
    }
    show(feature);
  } catch (e) {
    clearResult();
    status(e instanceof SyntaxError ? "Dosya okunamadı. KML veya GeoJSON seçin." : e.message, true);
  }
}
$("dosya").onchange = async (e) => {
  await openFile(e.target.files[0]);
  e.target.value = ""; // Aynı dosya yeniden seçilebilsin.
};
document.addEventListener("dragover", (e) => e.preventDefault());
document.addEventListener("drop", (e) => {
  e.preventDefault();
  openFile(e.dataTransfer.files[0]);
});

// ------------------------------------------------------------------- geçmiş
const STORE = "parsel-gecmis";
function readHistory() {
  try {
    const v = JSON.parse(localStorage.getItem(STORE));
    return Array.isArray(v) ? v : [];
  } catch {
    return [];
  }
}
function writeHistory(items) {
  try { localStorage.setItem(STORE, JSON.stringify(items)); } catch { /* gizli pencerede kapalı olabilir */ }
  renderHistory(items);
}
const remember = (item) => writeHistory([item, ...readHistory().filter((i) => i.key !== item.key)].slice(0, 10));
function renderHistory(items) {
  $("gecmis").hidden = !items.length;
  $("gecmisListe").replaceChildren(
    ...items.map((i) => {
      const li = document.createElement("li"), b = document.createElement("button"), s = document.createElement("small");
      b.textContent = i.baslik;
      s.textContent = i.yer;
      b.append(s);
      b.onclick = () => query(`parsel/${i.key}`);
      li.append(b);
      return li;
    }),
  );
}
$("temizle").onclick = () => writeHistory([]);

// ---------------------------------------------------------------- başlangıç
function openHash() {
  const key = location.hash.slice(1);
  if (/^\d+\/\d+\/\d+$/.test(key)) query(`parsel/${key}`);
}
try {
  live = (await api("durum")).canli;
} catch {
  // Statik barındırmada (GitHub Pages) sunucu yoktur; dosya kipinde kalınır.
}
$("form").hidden = !live;
$("dosyaPaneli").hidden = live;
$("aciklama").textContent = live
  ? "Bilgileri girin ya da haritada bir noktaya dokunun."
  : "TKGM'den indirdiğiniz parseli haritada inceleyin.";
if (live) {
  window.addEventListener("hashchange", openHash);
  renderHistory(readHistory());
  fill(il, "iller");
  openHash();
}
