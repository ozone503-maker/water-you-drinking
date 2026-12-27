#!/usr/bin/env python3
"""Merge every packet in packets/ into one master file and one map file.

Run from the repo root:  python3 scripts/merge_packets.py
Writes:
  data/master chains.json   every packet, keyed by PWSID
  data/chain pins.geojson   one line per system (source to tap) plus one pin per stop that has coordinates
  data/merge report.txt     counts, packets with problems, and status per state
"""
import json, glob, os, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQUIRED = ["pwsid", "system_name", "state", "chain", "fluoride", "recycled_water", "review"]

def main():
    master, problems, features = {}, [], []
    status = collections.Counter()
    for path in sorted(glob.glob(os.path.join(ROOT, "packets", "*", "*.json"))):
        name = os.path.relpath(path, ROOT)
        try:
            p = json.load(open(path))
        except Exception as e:
            problems.append(f"{name}: not valid JSON ({e})"); continue
        missing = [k for k in REQUIRED if k not in p]
        if missing:
            problems.append(f"{name}: missing {', '.join(missing)}")
        for s in p.get("chain", []):
            if not [u for u in s.get("sources", []) if u]:
                problems.append(f"{name}: step {s.get('step')} ({s.get('name')}) has no source URL")
        pid = p.get("pwsid") or os.path.basename(path)[:-5]
        master[pid] = p
        st = p.get("review", {}).get("status", "todo")
        status[(p.get("state", "?"), st)] += 1
        coords = [(s["lon"], s["lat"]) for s in p.get("chain", [])
                  if s.get("lat") is not None and s.get("lon") is not None]
        for s in p.get("chain", []):
            if s.get("lat") is not None and s.get("lon") is not None:
                features.append({"type": "Feature",
                    "geometry": {"type": "Point", "coordinates": [s["lon"], s["lat"]]},
                    "properties": {"pwsid": pid, "system": p.get("system_name"), "step": s.get("step"),
                                   "kind": s.get("kind"), "name": s.get("name"), "status": st}})
        if len(coords) >= 2:
            features.append({"type": "Feature",
                "geometry": {"type": "LineString", "coordinates": coords},
                "properties": {"pwsid": pid, "system": p.get("system_name"), "kind": "chain", "status": st,
                               "fluoride_added": p.get("fluoride", {}).get("added"),
                               "potable_reuse": p.get("recycled_water", {}).get("potable_reuse")}})
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    json.dump(master, open(os.path.join(ROOT, "data", "master chains.json"), "w"), indent=1)
    json.dump({"type": "FeatureCollection", "features": features},
              open(os.path.join(ROOT, "data", "chain pins.geojson"), "w"))
    lines = [f"packets merged: {len(master)}", f"map features: {len(features)}", ""]
    lines += ["status by state:"] + [f"  {k[0]} {k[1]}: {v}" for k, v in sorted(status.items())]
    lines += ["", f"problems ({len(problems)}):"] + ["  " + x for x in problems]
    open(os.path.join(ROOT, "data", "merge report.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))

if __name__ == "__main__":
    main()
