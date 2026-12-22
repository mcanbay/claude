// Geometri ve dışa aktarma yardımcıları (tarayıcı ve testler ortak kullanır).
const R = 6378137;
const rad = (d) => (d * Math.PI) / 180;

export function polygons(geometry) {
  if (geometry?.type === "Polygon") return [geometry.coordinates];
  if (geometry?.type === "MultiPolygon") return geometry.coordinates;
  return [];
}

export function distance([lon1, lat1], [lon2, lat2]) {
  const a =
    Math.sin(rad(lat2 - lat1) / 2) ** 2 +
    Math.cos(rad(lat1)) * Math.cos(rad(lat2)) * Math.sin(rad(lon2 - lon1) / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(a));
}

export function edges(geometry) {
  const out = [];
  for (const poly of polygons(geometry))
    for (const ring of poly)
      for (let i = 0; i + 1 < ring.length; i++) {
        const [a, b] = [ring[i], ring[i + 1]];
        const length = distance(a, b);
        if (length > 0.01) out.push({ mid: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], length });
      }
  return out;
}

// Dosyalardaki alan adları değişebilir; sitenin kullandığı adlara eşlenir.
const FIELDS = {
  il: "ilAd", ilad: "ilAd", iladi: "ilAd", ilce: "ilceAd", ilcead: "ilceAd", ilceadi: "ilceAd",
  mahalle: "mahalleAd", mahallead: "mahalleAd", mahalleadi: "mahalleAd", mahallekoy: "mahalleAd",
  mahalleid: "mahalleId", ada: "adaNo", adano: "adaNo", parsel: "parselNo", parselno: "parselNo",
  alan: "alan", tapualani: "alan", yuzolcum: "alan", nitelik: "nitelik",
  mevki: "mevkii", mevkii: "mevkii", pafta: "pafta", zeminkmdurum: "zeminKmdurum", zemintipi: "zeminKmdurum",
};
export function normalizeProps(raw) {
  const out = {};
  for (const [k, v] of Object.entries(raw ?? {})) {
    const key = k.toLocaleLowerCase("tr").replace(/ı/g, "i").normalize("NFD").replace(/[^a-z]/g, "");
    out[FIELDS[key] ?? k] = v;
  }
  if (typeof out.alan === "string") out.alan = out.alan.replace(/\s*m(²|2)\s*$/i, "");
  return out;
}

export function fromGeoJson(data) {
  const feature = data?.type === "FeatureCollection"
    ? data.features?.find((f) => polygons(f.geometry).length)
    : data?.type === "Feature" ? data : { geometry: data };
  if (!polygons(feature?.geometry)[0]?.[0]?.length) throw new Error("Dosyada parsel sınırı bulunamadı.");
  return { type: "Feature", geometry: feature.geometry, properties: normalizeProps(feature.properties) };
}

// `doc`: DOMParser ile çözümlenmiş KML belgesi.
export function fromKml(doc) {
  const all = (el, tag) => [...el.getElementsByTagNameNS("*", tag)];
  const placemark = all(doc, "Placemark").find((p) => all(p, "Polygon").length);
  if (!placemark) throw new Error("Dosyada parsel sınırı bulunamadı.");
  const ring = (el) => {
    const pts = all(el, "coordinates")[0]?.textContent.trim().split(/\s+/).map((c) => c.split(",").slice(0, 2).map(Number)) ?? [];
    if (pts.length < 3 || pts.some((c) => c.length < 2 || !c.every(Number.isFinite)))
      throw new Error("Dosyadaki koordinatlar okunamadı.");
    const [a, b] = [pts[0], pts.at(-1)];
    if (a[0] !== b[0] || a[1] !== b[1]) pts.push([...a]);
    return pts;
  };
  const coordinates = all(placemark, "Polygon").map((p) => [
    ...all(p, "outerBoundaryIs").map(ring),
    ...all(p, "innerBoundaryIs").map(ring),
  ]);
  const properties = {};
  for (const d of all(placemark, "Data")) properties[d.getAttribute("name")] = all(d, "value")[0]?.textContent.trim() ?? "";
  for (const d of all(placemark, "SimpleData")) properties[d.getAttribute("name")] = d.textContent.trim();
  return fromGeoJson({ type: "Feature", geometry: { type: "MultiPolygon", coordinates }, properties });
}

export const fmt = (n, digits = 2) =>
  n.toLocaleString("tr-TR", { minimumFractionDigits: digits, maximumFractionDigits: digits });

const xml = (s) =>
  String(s ?? "").replace(/[<>&"']/g, (c) => `&#${c.charCodeAt(0)};`);

export function toKml(feature, name) {
  const ring = (r) =>
    `<LinearRing><coordinates>${r.map((c) => `${c[0]},${c[1]},0`).join(" ")}</coordinates></LinearRing>`;
  const polys = polygons(feature.geometry)
    .map(
      ([outer, ...inner]) =>
        `<Polygon><outerBoundaryIs>${ring(outer)}</outerBoundaryIs>` +
        inner.map((r) => `<innerBoundaryIs>${ring(r)}</innerBoundaryIs>`).join("") +
        `</Polygon>`,
    )
    .join("");
  const data = Object.entries(feature.properties ?? {})
    .filter(([, v]) => v != null && v !== "" && typeof v !== "object")
    .map(([k, v]) => `<Data name="${xml(k)}"><value>${xml(v)}</value></Data>`)
    .join("");
  return (
    `<?xml version="1.0" encoding="UTF-8"?>\n<kml xmlns="http://www.opengis.net/kml/2.2"><Document>` +
    `<Placemark><name>${xml(name)}</name>` +
    `<Style><LineStyle><color>ff1400e6</color><width>3</width></LineStyle><PolyStyle><color>331400e6</color></PolyStyle></Style>` +
    `<ExtendedData>${data}</ExtendedData><MultiGeometry>${polys}</MultiGeometry></Placemark></Document></kml>\n`
  );
}
