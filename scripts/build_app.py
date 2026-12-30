#!/usr/bin/env python3
"""Build the phone web app into public/ for Vercel.

  python3 scripts/build_app.py

Copies app/ into public/ and writes public/chains.json: one compact record per
packet with no errors, holding the source-to-tap chain (following sellers) and the
at-the-tap answers. Vercel runs this on every push to main, so a merged packet
shows up in the app on the next deploy.
"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wyd

def main():
    root = wyd.ROOT
    out_dir = os.path.join(root, "public")
    if os.path.isdir(out_dir):
        shutil.rmtree(out_dir)
    shutil.copytree(os.path.join(root, "app"), out_dir)
    packets, _ = wyd.load_packets()
    master = wyd.load_master_list()
    data, held = {}, 0
    for pid, (path, p, err) in packets.items():
        if p is None or any(x.level == "error" for x in wyd.validate_packet(path, p, packets, master)):
            held += 1
            continue
        e = wyd.effective(pid, packets)
        chain = []
        for owner, s in e["chain"]:
            chain.append({"name": s.get("name"), "kind": s.get("kind"),
                          "what": s.get("what_happens_here", ""),
                          "lat": s.get("lat"), "lon": s.get("lon"),
                          "via": None if owner == pid else (packets[owner][1] or {}).get("system_name", owner),
                          "source": next((u for u in s.get("sources", []) if u), None)})
        data[pid] = {
            "name": p.get("system_name"), "state": p.get("state"), "area": p.get("city_or_area"),
            "population": p.get("population_served"), "website": p.get("utility_website"),
            "status": p.get("review", {}).get("status"),
            "final": wyd.all_final(e),
            "fluoride": e["fluoride"], "reuse": e["potable_reuse"], "filtered": e["filtered"],
            "fluoride_source": next((u for u in (p.get("fluoride_local") or {}).get("sources", []) if u), None),
            "reuse_source": next((u for u in (p.get("recycled_water_local") or {}).get("sources", []) if u), None),
            "notes": e["notes"],
            "treatment": e["treatment"],
            "backups": [{"name": b.get("name"), "when": b.get("when_used")} for b in p.get("backup_sources") or []],
            "chain": chain,
        }
    with open(os.path.join(out_dir, "chains.json"), "w") as fh:
        json.dump(data, fh, separators=(",", ":"), ensure_ascii=False)
    print(f"public/ built: {len(data)} systems in the app, {held} held back for validator errors")

if __name__ == "__main__":
    main()
