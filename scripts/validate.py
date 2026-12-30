#!/usr/bin/env python3
"""Check every packet and say what's wrong, at three levels.

  python3 scripts/validate.py            all packets
  python3 scripts/validate.py OR         one state

errors          must be fixed before the packet can merge (at any status)
final blockers  fine while built, must be cleared before final
check blockers  fine while built, must be cleared before checked
warnings        worth a look, never block

A blocker turns into an error once the packet's status says it should be cleared.
Exit code is 1 if any packet has an error.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wyd

def main():
    only = sys.argv[1].upper() if len(sys.argv) > 1 else None
    packets, dupes = wyd.load_packets()
    master = wyd.load_master_list()
    bad = 0
    for pid, path in dupes:
        print(f"ERROR {os.path.relpath(path, wyd.ROOT)}: duplicate PWSID {pid}")
        bad += 1
    for pid, (path, p, err) in sorted(packets.items()):
        if only and os.path.basename(os.path.dirname(path)) != only:
            continue
        found = wyd.validate_packet(path, p, packets, master)
        status = (p or {}).get("review", {}).get("status", "?")
        name = os.path.relpath(path, wyd.ROOT)
        errs = [x for x in found if x.level == "error"]
        bad += bool(errs)
        print(f"{name} [{status}]: {len(errs)} errors, "
              f"{sum(x.level == 'final_blocker' for x in found)} final blockers, "
              f"{sum(x.level == 'check_blocker' for x in found)} check blockers, "
              f"{sum(x.level == 'warning' for x in found)} warnings")
        for x in found:
            print(f"   {x.level:13} {x.code:18} {x.msg}")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
