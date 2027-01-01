#!/usr/bin/env python3
"""Test cases for the validator and the at-the-tap (effective) answers.
Run: python3 tests/test_rules.py
"""
import copy, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import wyd

SRC = ["https://example.gov/report"]

def packet(pid, state="ZZ", fl="no", reuse="none", filt="yes", own=True, buys=None, status="built"):
    chain = []
    if own:
        chain.append({"step": 1, "kind": "river", "name": "Some River", "lat": None, "lon": None, "sources": SRC})
    chain.append({"step": len(chain) + 1, "kind": "service_area", "name": "Taps", "lat": None, "lon": None, "sources": SRC})
    return {"pwsid": pid, "system_name": pid, "state": state, "city_or_area": "x", "population_served": 1,
            "epa_source_type": "Surface water", "utility_website": "https://example.gov",
            "buys_water_from": buys or [], "chain": chain, "backup_sources": [],
            "treatment_local": {"steps": [], "filtered": filt, "sources": SRC},
            "fluoride_local": {"added": fl, "sources": SRC},
            "recycled_water_local": {"potable_reuse": reuse, "sources": SRC},
            "open_questions": [],
            "review": {"status": status, "built_by": "Muse", "built_on": "2026-12-30"}}

def buy(pid, share="all", pct=None):
    return {"pwsid": pid, "name": pid, "share_type": share, "share_percent": pct, "sources": SRC}

def world(*ps):
    return {p["pwsid"]: (f"/x/packets/{p['state']}/{p['pwsid']}.json", p, None) for p in ps}

def codes(p, w):
    return {x.code for x in wyd.validate_packet(w[p["pwsid"]][0], p, w)}

fails = 0
def check(name, got, want):
    global fails
    ok = got == want
    fails += not ok
    print(("ok   " if ok else "FAIL ") + name + ("" if ok else f": got {got}, want {want}"))

# --- effective answers (Decision 1)
seller = packet("ZZ0000001", fl="yes", reuse="none", filt="yes")
buyer = packet("ZZ0000002", fl="no", own=False, filt="n/a", buys=[buy("ZZ0000001")])
w = world(seller, buyer)
check("buyer of a fluoridating seller gets fluoride", wyd.effective("ZZ0000002", w)["fluoride"], "yes")

local = packet("ZZ0000003", fl="no", reuse="none", filt="no", buys=[buy("ZZ0000001", "blend", 40)])
w = world(seller, local)
e = wyd.effective("ZZ0000003", w)
check("blend of own unfluoridated wells and fluoridated purchase is partly", e["fluoride"], "partly")
check("blend filtered is partly", e["filtered"], "partly")

s2 = packet("ZZ0000004", fl="no", reuse="indirect", filt="yes")
two = packet("ZZ0000005", own=False, filt="n/a", buys=[buy("ZZ0000001", "blend"), buy("ZZ0000004", "blend")])
w = world(seller, s2, two)
e = wyd.effective("ZZ0000005", w)
check("two sellers, one fluoridates: partly", e["fluoride"], "partly")
check("two sellers, one indirect reuse: indirect", e["potable_reuse"], "indirect")

orphan = packet("ZZ0000006", own=False, filt="n/a", buys=[buy("ZZ0000099")])
w = world(orphan)
check("missing seller makes answers unknown", wyd.effective("ZZ0000006", w)["fluoride"], "unknown")
check("missing seller is a final blocker", "seller_missing" in codes(orphan, w), True)

a = packet("ZZ0000007", own=False, filt="n/a", buys=[buy("ZZ0000008")])
b = packet("ZZ0000008", own=False, filt="n/a", buys=[buy("ZZ0000007")])
w = world(a, b)
check("seller loop is an error", "seller_cycle" in codes(a, w), True)
check("seller loop doesn't hang lookup", wyd.effective("ZZ0000007", w)["fluoride"], "unknown")

em = packet("ZZ0000009", fl="no", buys=[buy("ZZ0000001", "emergency")])
w = world(seller, em)
check("emergency purchase stays out of the table answer", wyd.effective("ZZ0000009", w)["fluoride"], "no")

unk = packet("ZZ0000010", fl="unknown")
nob = packet("ZZ0000011", fl="no", own=False, filt="n/a", buys=[buy("ZZ0000010")])
w = world(unk, nob)
check("seller unknown means buyer can't say a clean no", wyd.effective("ZZ0000011", w)["fluoride"], "unknown")

adds = packet("ZZ0000012", fl="yes", own=False, filt="n/a", buys=[buy("ZZ0000004")])
w = world(s2, adds)
check("buyer that adds its own fluoride is yes", wyd.effective("ZZ0000012", w)["fluoride"], "yes")

m1 = packet("ZZ0000013", buys=[buy("ZZ0000014", "emergency")])
m2 = packet("ZZ0000014", buys=[buy("ZZ0000013", "emergency")])
w = world(m1, m2)
check("two-way emergency hookup is not a loop", "seller_cycle" in codes(m1, w), False)

ns = packet("ZZ0000015", buys=[{"pwsid": "", "name": "A", "share_type": "blend", "share_percent": None, "sources": SRC},
                               {"pwsid": "", "name": "B", "share_type": "blend", "share_percent": None, "sources": SRC}])
w = world(ns)
check("two sellers without IDs aren't duplicates", "dupe_seller" in codes(ns, w), False)

# --- validator (Decision 2)
p = packet("ZZ0000020"); p["fluoride_local"]["added"] = "maybe"
w = world(p); check("bad enum is an error", "bad_enum" in codes(p, w), True)

p = packet("ZZ0000021"); p["fluoride_local"]["sources"] = []
w = world(p); check("missing source on a fact block is a check blocker", "no_source" in codes(p, w), True)

p = packet("ZZ0000022"); p["chain"][0].update(lat=45.0, lon=-122.0, coords_quality="estimate")
w = world(p); check("estimated coordinates block final", "estimated_coords" in codes(p, w), True)

p = packet("ZZ0000023", status="final")
w = world(p); check("built straight to final is an error", "status_skip" in codes(p, w), True)

p = packet("ZZ0000024"); p["chain"][0].update(kind="intake", lat=45.0, lon=-122.0, coords_quality="gnis")
w = world(p); check("pin on an unpublished intake is an error", "private_pin" in codes(p, w), True)

p = packet("ZZ0000025"); p["fluoride"] = {"added": "no"}
w = world(p); check("old field name is an error", "old_field" in codes(p, w), True)

p = packet("ZZ0000026"); w = world(p)
w["ZZ0000026"] = ("/x/packets/ZZ/ZZ0000999.json", p, None)
check("filename must match PWSID", "filename_mismatch" in codes(p, w), True)

p = packet("ZZ0000027", status="checked"); p["review"].update(checked_by="Muse", checked_on="2026-12-30")
w = world(p); check("builder can't check its own packet", "same_bot" in codes(p, w), True)

p = packet("ZZ0000028"); p["fluoride_local"]["added"] = "yes | no | unknown"
w = world(p); check("leftover template text is an error", "template_text" in codes(p, w), True)

good = packet("ZZ0000029"); w = world(good)
check("clean built packet has no errors", [x for x in wyd.validate_packet(w["ZZ0000029"][0], good, w) if x.level == "error"], [])

p = packet("ZZ0000031", filt="partly"); w = world(p)
check("local filtered partly is allowed", "bad_enum" in codes(p, w), False)
check("own water partly filtered shows partly at the tap", wyd.effective("ZZ0000031", w)["filtered"], "partly")

sel = packet("ZZ0000032", fl="yes"); b = packet("ZZ0000033", fl="no", own=True, buys=[buy("ZZ0000032", "all")])
w = world(sel, b)
check("buyer of all its water that repeats the seller's sources gets the seller's answer", wyd.effective("ZZ0000033", w)["fluoride"], "yes")

p = packet("ZZ0000034", fl="partly"); w = world(p)
check("local fluoride partly is allowed", "bad_enum" in codes(p, w), False)
check("own water partly fluoridated shows partly at the tap", wyd.effective("ZZ0000034", w)["fluoride"], "partly")

p = packet("ZZ0000035", filt="unknown"); w = world(p)
check("unknown filtered blocks final", "filtered_unknown" in codes(p, w), True)

p = packet("ZZ0000036", status="checked"); p["population_served"] = None; p["special"] = "wholesaler_only"; w = world(p)
check("wholesaler-only seller may leave population empty", "missing_field" in codes(p, w), False)
p = packet("ZZ0000037", status="checked"); p["population_served"] = None; w = world(p)
check("retail system still needs a population", "missing_field" in codes(p, w), True)

sel = packet("ZZ0000038", fl="partly"); b = packet("ZZ0000039", fl="no", own=False, buys=[buy("ZZ0000038", "all")])
b["buys_water_from"][0]["delivered"] = {"fluoride": "yes", "sources": SRC}; w = world(sel, b)
check("a buyer fed only by the fluoridated plant of a partly seller gets yes", wyd.effective("ZZ0000039", w)["fluoride"], "yes")
b["buys_water_from"][0]["delivered"] = {"fluoride": "yes"}; w = world(sel, b)
check("a delivered override needs sources", "missing_source" in codes(b, w), True)

print(f"\n{fails} failed")
sys.exit(1 if fails else 0)
