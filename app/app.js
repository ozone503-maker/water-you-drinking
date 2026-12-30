// Water You Drinking: phone lookup.
// 1. Get a point: GPS first, typed address or city as backup (OpenStreetMap geocoder).
// 2. Ask EPA's community water system service areas which system covers that point.
// 3. Show that system's chain from source to tap and what's in the glass, from chains.json.

const EPA = "https://services.arcgis.com/cJ9YHowT8TU7DUyn/ArcGIS/rest/services/Water_System_Boundaries/FeatureServer/0/query";
const GEOCODE = "https://nominatim.openstreetmap.org/search";

const $ = (id) => document.getElementById(id);
let chains = null;
let map = null, layer = null;

const SAY = {
  fluoride: { yes: "Added", no: "Not added", partly: "Added to part of the supply", unknown: "Not known yet" },
  reuse: {
    none: "None", planned: "Planned, not yet in use",
    indirect: "Some (treated wastewater goes back into the source first)",
    direct: "Yes, piped straight in", unknown: "Not known yet",
  },
  filtered: { yes: "Filtered", no: "Not filtered", partly: "Part of the supply", unknown: "Not known yet", "n/a": "Not known yet" },
};

async function loadChains() {
  if (!chains) chains = await (await fetch("chains.json")).json();
  return chains;
}

function say(text) { $("msg").textContent = text; }

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

function safeUrl(u) {
  return /^https?:\/\//i.test(u || "") ? u : null;
}

async function systemsAt(lat, lon) {
  const params = new URLSearchParams({
    geometry: `${lon},${lat}`, geometryType: "esriGeometryPoint", inSR: "4326",
    spatialRel: "esriSpatialRelIntersects", where: "1=1",
    outFields: "PWSID,PWS_Name,Population_Served_Count,Symbology_Field",
    returnGeometry: "true", outSR: "4326", geometryPrecision: "5", maxAllowableOffset: "0.0005", f: "json",
  });
  const r = await fetch(`${EPA}?${params}`);
  const d = await r.json();
  if (d.error) throw new Error("EPA service error");
  return (d.features || []).sort((a, b) =>
    (b.attributes.Population_Served_Count || 0) - (a.attributes.Population_Served_Count || 0));
}

async function geocode(q) {
  const params = new URLSearchParams({ format: "json", limit: "1", countrycodes: "us", q });
  const r = await fetch(`${GEOCODE}?${params}`, { headers: { "Accept-Language": "en" } });
  const d = await r.json();
  if (!d.length) return null;
  return { lat: +d[0].lat, lon: +d[0].lon, label: d[0].display_name };
}

function ensureMap() {
  $("map").hidden = false;
  if (!map) {
    map = L.map("map", { zoomControl: true });
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 18, attribution: "&copy; OpenStreetMap contributors",
    }).addTo(map);
  }
  if (layer) layer.remove();
  layer = L.featureGroup().addTo(map);
}

function drawMap(lat, lon, features, first) {
  ensureMap();
  L.circleMarker([lat, lon], { radius: 8, color: "#06345a", fillColor: "#0b6fb8", fillOpacity: 1 })
    .bindPopup("You are here").addTo(layer);
  for (const f of features) {
    for (const ring of f.geometry?.rings || []) {
      L.polygon(ring.map(([x, y]) => [y, x]), { color: "#0b6fb8", weight: 1, fillOpacity: 0.08 }).addTo(layer);
    }
  }
  const pins = (first?.chain || []).filter((s) => s.lat != null && s.lon != null);
  for (const s of pins) {
    L.marker([s.lat, s.lon]).bindPopup(`<b>${esc(s.name)}</b><br>${esc(s.kind)}`).addTo(layer);
  }
  if (pins.length) {
    L.polyline([...pins.map((s) => [s.lat, s.lon]), [lat, lon]], { color: "#06345a", dashArray: "6 6" }).addTo(layer);
  }
  map.fitBounds(layer.getBounds().pad(0.15));
  setTimeout(() => map.invalidateSize(), 50);
}

function card(attrs, rec) {
  const name = rec?.name || attrs.PWS_Name;
  const pop = (rec?.population || attrs.Population_Served_Count || 0).toLocaleString();
  if (!rec) {
    return `<div class="card"><h2>${esc(name)}</h2>
      <p class="sub">Serves about ${pop} people.</p>
      <p>This system isn't traced yet. We're starting with the 10 biggest systems in every state.</p></div>`;
  }
  const badge = rec.final
    ? `<span class="badge final">Checked</span>`
    : `<span class="badge wait">Still being checked</span>`;
  const link = (u, t) => (safeUrl(u) ? ` <a href="${esc(safeUrl(u))}" target="_blank" rel="noopener">${t}</a>` : "");
  const steps = rec.chain.map((s) => `<li><b>${esc(s.name)}</b>${s.via ? ` <span class="via">from ${esc(s.via)}</span>` : ""}
      ${s.what ? `<small>${esc(s.what)}</small>` : ""}</li>`).join("");
  const backups = rec.backups.length
    ? `<p class="notes"><b>Backup:</b> ${rec.backups.map((b) => esc(b.name) + (b.when ? ` (${esc(b.when)})` : "")).join("; ")}</p>` : "";
  const notes = rec.notes.length ? `<p class="notes">${rec.notes.map(esc).join(" ")}</p>` : "";
  return `<div class="card">
    <h2>${esc(name)}</h2>
    <p class="sub">${esc(rec.area || "")} · serves about ${pop} people · ${badge}</p>
    <div class="answers">
      <div class="ans"><b>Fluoride</b><span>${SAY.fluoride[rec.fluoride] || "Not known yet"}</span>${link(rec.fluoride_source, "source")}</div>
      <div class="ans"><b>Recycled water</b><span>${SAY.reuse[rec.reuse] || "Not known yet"}</span>${link(rec.reuse_source, "source")}</div>
      <div class="ans"><b>Filtered</b><span>${SAY.filtered[rec.filtered] || "Not known yet"}</span></div>
    </div>
    <p><b>From the source to your tap:</b></p>
    <ol class="chain">${steps}</ol>
    ${backups}${notes}
    ${safeUrl(rec.website) ? `<p class="notes"><a href="${esc(safeUrl(rec.website))}" target="_blank" rel="noopener">Utility website</a></p>` : ""}
  </div>`;
}

async function lookup(lat, lon, label) {
  say("Finding your water system…");
  $("results").innerHTML = "";
  try {
    const [data, features] = await Promise.all([loadChains(), systemsAt(lat, lon)]);
    if (!features.length) {
      say("No public water system is mapped here. This spot may be on a private well.");
      drawMap(lat, lon, [], null);
      return;
    }
    const recs = features.map((f) => data[f.attributes.PWSID]);
    $("results").innerHTML = features.map((f, i) => card(f.attributes, recs[i])).join("");
    say(features.length > 1
      ? `${features.length} water systems overlap here. Biggest first.`
      : (label ? `Showing water for ${label}` : ""));
    drawMap(lat, lon, features, recs[0]);
  } catch (e) {
    say("Couldn't reach the water system map just now. Try again in a moment.");
  }
}

$("gps").addEventListener("click", () => {
  if (!navigator.geolocation) return say("This phone can't share its location. Type an address instead.");
  say("Getting your location…");
  navigator.geolocation.getCurrentPosition(
    (p) => lookup(p.coords.latitude, p.coords.longitude),
    () => say("Location is off. Type an address or city instead."),
    { enableHighAccuracy: true, timeout: 15000 },
  );
});

$("addr").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const q = $("q").value.trim();
  if (!q) return;
  say("Looking up that address…");
  try {
    const g = await geocode(q);
    if (!g) return say("Couldn't find that place. Try adding the city and state.");
    lookup(g.lat, g.lon, g.label);
  } catch (e) {
    say("Couldn't look up that address just now.");
  }
});
