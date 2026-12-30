#!/usr/bin/env python3
"""Build everything the app reads from the packets. Packets are the only hand-edited truth.

Run from the repo root:  python3 scripts/merge_packets.py
Only the integrator (Claude) commits what this writes, so bots never collide on these files.

Writes:
  data/master chains.json        every packet, plus derived sells_water_to and the at-the-tap answers
  data/chain pins.geojson        one line per system (source to tap) plus a pin per stop with coordinates
  data/status by state.csv       built / checked / final counts per state, and who holds the claim
  data/merge report.txt          validator results for every packet
  data/... master list.csv       its status column is rewritten from the packets (don't hand-edit it)
"""
import csv, collections, glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wyd

def main():
    root = wyd.ROOT
    packets, dupes = wyd.load_packets()
    master = wyd.load_master_list()
    report, out, features = [], {}, []
    sells = collections.defaultdict(list)
    for pid, (path, p, err) in packets.items():
        for b in (p or {}).get("buys_water_from") or []:
            if b.get("pwsid"):
                sells[b["pwsid"]].append({"pwsid": pid, "name": (p or {}).get("system_name"),
                                          "share_type": b.get("share_type")})
    n_err = 0
    for pid, path in dupes:
        report.append(f"ERROR duplicate PWSID {pid} in {os.path.relpath(path, root)} (skipped)")
        n_err += 1
    for pid, (path, p, err) in sorted(packets.items()):
        name = os.path.relpath(path, root)
        found = wyd.validate_packet(path, p, packets, master)
        errs = [x for x in found if x.level == "error"]
        for x in found:
            report.append(f"{x.level:13} {name}: {x.code}: {x.msg}")
        if errs:
            n_err += 1
            continue  # a packet with errors stays out of the app files
        q = dict(p)
        q["sells_water_to"] = sells.get(pid, [])
        e = wyd.effective(pid, packets)
        q["at_the_tap"] = {k: e[k] for k in ("fluoride", "potable_reuse", "filtered", "notes", "treatment")}
        q["at_the_tap"]["all_sources_final"] = wyd.all_final(e)
        q["at_the_tap"]["from"] = e["from"]
        out[pid] = q
        st = p.get("review", {}).get("status")
        coords = []
        for s in p.get("chain") or []:
            if s.get("lat") is not None and s.get("lon") is not None:
                coords.append([s["lon"], s["lat"]])
                features.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [s["lon"], s["lat"]]},
                                 "properties": {"pwsid": pid, "system": p.get("system_name"), "step": s.get("step"),
                                                "kind": s.get("kind"), "name": s.get("name"), "status": st,
                                                "coords_quality": s.get("coords_quality")}})
        if len(coords) >= 2:
            features.append({"type": "Feature", "geometry": {"type": "LineString", "coordinates": coords},
                             "properties": {"pwsid": pid, "system": p.get("system_name"), "kind": "chain", "status": st,
                                            "fluoride": e["fluoride"], "potable_reuse": e["potable_reuse"],
                                            "filtered": e["filtered"]}})
    d = os.path.join(root, "data")
    json.dump(out, open(os.path.join(d, "master chains.json"), "w"), indent=1, ensure_ascii=False)
    json.dump({"type": "FeatureCollection", "features": features}, open(os.path.join(d, "chain pins.geojson"), "w"))

    # master list status column, derived
    files = sorted(glob.glob(os.path.join(d, "*master list*.csv")))
    counts = collections.defaultdict(collections.Counter)
    if files:
        rows = list(csv.DictReader(open(files[-1], newline="")))
        for r in rows:
            p = (packets.get(r["pwsid"]) or (None, None, None))[1]
            r["status"] = (p or {}).get("review", {}).get("status", "todo")
            if r["tier"] == "core":
                counts[r["state"]][r["status"]] += 1
        with open(files[-1], "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader(); w.writerows(rows)
    claims = {}
    for c in glob.glob(os.path.join(root, "claims", "*.json")):
        try:
            j = json.load(open(c)); claims[j.get("state")] = j
        except Exception:
            pass
    with open(os.path.join(d, "status by state.csv"), "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["state", "todo", "built", "checked", "final", "claimed_by", "claim_stage", "claimed_at"])
        for s in sorted(counts):
            c, cl = counts[s], claims.get(s, {})
            w.writerow([s, c["todo"], c["built"], c["checked"], c["final"],
                        cl.get("bot", ""), cl.get("stage", ""), cl.get("claimed_at", "")])
    tot = collections.Counter()
    for c in counts.values():
        tot.update(c)
    head = [f"packets: {len(packets)} (in app files: {len(out)}, held back for errors: {n_err})",
            f"core 500: final {tot['final']}, checked {tot['checked']}, built {tot['built']}, todo {tot['todo']}",
            f"map features: {len(features)}", ""]
    open(os.path.join(d, "merge report.txt"), "w").write("\n".join(head + report) + "\n")
    print("\n".join(head + report))

if __name__ == "__main__":
    main()
