#!/usr/bin/env python3
"""Where does the tap water here come from?

  python3 scripts/lookup.py --latlon 45.5189 -122.6793      (GPS, the main way)
  python3 scripts/lookup.py --address "1120 SW 5th Ave, Portland, OR"   (backup)

1. An address is turned into lat/long with the US Census geocoder (free, no key).
2. The point is checked against EPA's community water system service areas
   (Water_System_Boundaries feature service) to find the PWSID.
3. The PWSID's packet is read from data/master chains.json and the chain is printed
   from source to tap, with fluoride and recycled water answers.
Two systems can overlap at a boundary, so every match is shown, biggest first.
"""
import argparse, json, os, sys, urllib.parse, urllib.request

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

def show(pwsid, master):
    p = master.get(pwsid)
    if not p:
        print(f"  No packet yet for {pwsid}. It's on the list, the bots haven't traced it yet.")
        return
    status = p.get("review", {}).get("status")
    print(f"  {p['system_name']} ({pwsid}), packet status: {status}")
    for s in p["chain"]:
        print(f"   {s['step']:>2}. {s['name']} [{s['kind']}]")
    for b in p.get("backup_sources", []):
        print(f"   backup: {b['name']}")
    print(f"  Fluoride added: {p['fluoride']['added']}")
    print(f"  Recycled (potable reuse): {p['recycled_water']['potable_reuse']}")
    print(f"  Filtered: {p.get('treatment', {}).get('filtered', 'unknown')}")

def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--latlon", nargs=2, type=float, metavar=("LAT", "LON"))
    g.add_argument("--address")
    g.add_argument("--pwsid", help="skip the map step and show one system's chain")
    a = ap.parse_args()
    master = json.load(open(os.path.join(ROOT, "data", "master chains.json")))
    if a.pwsid:
        show(a.pwsid, master); return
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
        print(f"Water system here: {r['PWS_Name']} ({r['PWSID']}), serves {r.get('Population_Served_Count')}")
        show(r["PWSID"], master)

if __name__ == "__main__":
    main()
