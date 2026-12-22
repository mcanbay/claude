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
