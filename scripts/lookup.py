#!/usr/bin/env python3
"""Where does the tap water here come from?

  python3 scripts/lookup.py --latlon 45.5189 -122.6793      (GPS, the main way)
  python3 scripts/lookup.py --address "1120 SW 5th Ave, Portland, OR"   (backup)

1. An address is turned into lat/long with the US Census geocoder (free, no key).
2. The point is checked against EPA's community water system service areas
   (Water_System_Boundaries feature service) to find the PWSID.
3. The PWSID's packet is read and the chain is printed from source to tap. If the city buys
   water, the seller's chain and answers are followed automatically (see DECISIONS.md).
Two systems can overlap at a boundary, so every match is shown, biggest first.
"""
import argparse, json, os, sys, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wyd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EPA = ("https://services.arcgis.com/cJ9YHowT8TU7DUyn/ArcGIS/rest/services/"
       "Water_System_Boundaries/FeatureServer/0/query")
CENSUS = "https://geocoding.geo.census.gov/geocoder/locations/onelineaddress"

def get(url, params):
    with urllib.request.urlopen(url + "?" + urllib.parse.urlencode(params), timeout=60) as r:
        return json.load(r)

def geocode(address):
    d = get(CENSUS, {"address": address, "benchmark": "Public_AR_Current", "format": "json"})
    m = d["result"]["addressMatches"]
    if not m:
        sys.exit("No match for that address.")
    c = m[0]["coordinates"]
    return c["y"], c["x"], m[0]["matchedAddress"]

def systems_at(lat, lon):
    d = get(EPA, {"geometry": f"{lon},{lat}", "geometryType": "esriGeometryPoint", "inSR": 4326,
                  "spatialRel": "esriSpatialRelIntersects", "where": "1=1", "outFields": "*",
                  "returnGeometry": "false", "f": "json"})
    if "error" in d:
        sys.exit(f"EPA service error: {d['error']}")
    rows = [f["attributes"] for f in d.get("features", [])]
    return sorted(rows, key=lambda a: -(a.get("Population_Served_Count") or 0))

def show(pwsid, packets):
    entry = packets.get(pwsid)
    if not entry or not entry[1]:
        print(f"  No packet yet for {pwsid}. It's on the list, the bots haven't traced it yet.")
        return
    p = entry[1]
    e = wyd.effective(pwsid, packets)
    print(f"  {p['system_name']} ({pwsid}), packet status: {p.get('review', {}).get('status')}")
    for owner, s in e["chain"]:
        tag = "" if owner == pwsid else f" (via {owner})"
        print(f"   - {s['name']} [{s['kind']}]{tag}")
    for b in p.get("backup_sources", []):
        print(f"   backup: {b['name']}")
    print(f"  In your glass: fluoride {e['fluoride']}, recycled water {e['potable_reuse']}, filtered {e['filtered']}")
    for n in e["notes"]:
        print(f"   note: {n}")
    if not wyd.all_final(e):
        print("  Still being checked, not final yet.")

def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--latlon", nargs=2, type=float, metavar=("LAT", "LON"))
    g.add_argument("--address")
    g.add_argument("--pwsid", help="skip the map step and show one system's chain")
    a = ap.parse_args()
    packets, _ = wyd.load_packets()
    if a.pwsid:
        show(a.pwsid, packets); return
    if a.address:
        lat, lon, matched = geocode(a.address)
        print(f"Address matched: {matched} ({lat:.5f}, {lon:.5f})")
    else:
        lat, lon = a.latlon
    rows = systems_at(lat, lon)
    if not rows:
        print("No community water system mapped here (likely a private well area).")
        return
    for r in rows:
        how = r.get("Symbology_Field") or "unknown"
        print(f"Water system here: {r['PWS_Name']} ({r['PWSID']}), serves {r.get('Population_Served_Count')}, boundary: {how}")
        show(r["PWSID"], packets)

if __name__ == "__main__":
    main()
