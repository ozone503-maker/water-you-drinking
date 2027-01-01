"""Shared logic for Water You Drinking: load packets, validate them, and work out
what is actually in the glass at the tap (the "effective" answers) by following
the water back through every system a city buys from.

Used by validate.py, merge_packets.py and lookup.py. See DECISIONS.md for why
each rule is the way it is.
"""
import csv, glob, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

STATUSES = ["todo", "built", "checked", "final", "inactive"]
KINDS = {"watershed", "snowpack", "lake", "river", "reservoir", "aquifer", "well_field",
         "spring", "desalination", "reclaimed_water", "intake", "treatment_plant",
         "pipeline", "storage", "service_area"}
YES_NO_UNKNOWN = {"yes", "no", "unknown"}
REUSE = {"none", "planned", "indirect", "direct", "unknown"}
SHARE_TYPES = {"all", "blend", "seasonal", "emergency"}
COORDS_QUALITY = {"published", "gnis", "geocoded", "estimate"}
SPECIAL = {"", "military", "campus", "seasonal_population", "wholesaler_only"}
URL_RE = re.compile(r"^https?://[^\s/]+\.[^\s]+$")
PWSID_RE = re.compile(r"^[A-Z]{2}[A-Z0-9]{7}$")
PLACEHOLDER_RE = re.compile(r"\|")  # template enum text like "yes | no | unknown"

# ---------------------------------------------------------------- loading

def load_packets(root=ROOT, folder="packets"):
    """Return {pwsid: (path, packet_or_None, load_error_or_None)}; duplicates listed separately."""
    out, dupes = {}, []
    for path in sorted(glob.glob(os.path.join(root, folder, "*", "*.json"))):
        try:
            p = json.load(open(path))
            err = None
        except Exception as e:
            p, err = None, f"not valid JSON ({e})"
        pid = (p or {}).get("pwsid") or os.path.basename(path)[:-5]
        if pid in out:
            dupes.append((pid, path))
        else:
            out[pid] = (path, p, err)
    return out, dupes


def load_master_list(root=ROOT):
    files = glob.glob(os.path.join(root, "data", "*master list*.csv"))
    if not files:
        return {}
    rows = list(csv.DictReader(open(sorted(files)[-1], newline="")))
    return {r["pwsid"]: r for r in rows}

# ---------------------------------------------------------------- validation

class Finding:
    # level: "error" (packet can't merge), "final_blocker" (can't be final),
    # "check_blocker" (can't be checked), "warning"
    def __init__(self, level, code, msg):
        self.level, self.code, self.msg = level, code, msg

    def __repr__(self):
        return f"{self.level}:{self.code}: {self.msg}"


def _urls(block):
    return [u for u in (block or {}).get("sources", []) if isinstance(u, str) and u.strip()]


def _check_sources(block, where, f):
    urls = _urls(block)
    if not urls:
        f.append(Finding("check_blocker", "no_source", f"{where} has no source URL"))
    for u in urls:
        if not URL_RE.match(u):
            f.append(Finding("error", "bad_url", f"{where} has a malformed URL: {u}"))


def validate_packet(path, p, packets, master=None):
    """Return a list of Findings for one packet. packets is the full {pwsid: (path, p, err)} map."""
    f = []
    if p is None:
        return [Finding("error", "bad_json", "packet is not valid JSON")]
    status = p.get("review", {}).get("status", "todo")
    if status not in STATUSES:
        f.append(Finding("error", "bad_status", f"review.status '{status}' not one of {STATUSES}"))

    # identity
    for k in ["pwsid", "system_name", "state", "city_or_area", "population_served",
              "epa_source_type", "utility_website"]:
        v = p.get(k)
        if k == "population_served" and p.get("special") == "wholesaler_only":
            continue  # no retail taps, so no retail population to record
        if v in (None, "", []):
            lvl = "error" if k in ("pwsid", "system_name", "state") else "check_blocker"
            f.append(Finding(lvl, "missing_field", f"{k} is empty"))
    pid = p.get("pwsid", "")
    if pid and not PWSID_RE.match(pid) and not pid.startswith("UTAH"):
        f.append(Finding("error", "bad_pwsid", f"PWSID '{pid}' doesn't look like an EPA ID"))
    fname = os.path.basename(path)[:-5]
    if pid and fname != pid:
        f.append(Finding("error", "filename_mismatch", f"file is {fname}.json but PWSID is {pid}"))
    folder = os.path.basename(os.path.dirname(path))
    if p.get("state") and folder != p.get("state"):
        f.append(Finding("error", "folder_mismatch", f"packet sits in {folder}/ but state is {p.get('state')}"))
    if p.get("utility_website") and not URL_RE.match(p["utility_website"]):
        f.append(Finding("error", "bad_url", "utility_website is not a URL"))
    if p.get("special", "") not in SPECIAL:
        f.append(Finding("error", "bad_enum", f"special '{p.get('special')}' not one of {sorted(SPECIAL)}"))

    # master list match
    if master is not None and pid:
        row = master.get(pid)
        if row is None:
            f.append(Finding("warning", "not_on_list", "PWSID is not on the master list (fine for a seller traced as an extra)"))
        else:
            if row["state"] != p.get("state"):
                f.append(Finding("error", "state_mismatch", f"master list says {row['state']}"))
            try:
                if int(float(row["population_served"])) != int(p.get("population_served") or -1):
                    f.append(Finding("warning", "population_differs",
                                     f"EPA list says {row['population_served']}; keep EPA's number in population_served and explain in population_note"))
            except ValueError:
                pass

    # leftover template text anywhere
    blob = json.dumps(p)
    if " | " in blob and re.search(r'"(?:[a-z_]+ \| )+[a-z_]+"', blob):
        f.append(Finding("error", "template_text", "a field still holds template choices like 'yes | no | unknown'"))

    # chain
    chain = p.get("chain") or []
    if not chain:
        if not p.get("buys_water_from"):
            f.append(Finding("error", "no_chain", "no chain steps and no seller"))
    steps = [s.get("step") for s in chain]
    if steps != list(range(1, len(chain) + 1)):
        f.append(Finding("error", "step_order", f"steps should run 1..{len(chain)}, got {steps}"))
    if chain and chain[-1].get("kind") != "service_area":
        f.append(Finding("warning", "no_tap_step", "last step isn't a service_area (the taps)"))
    for s in chain:
        where = f"step {s.get('step')} ({s.get('name') or 'unnamed'})"
        if s.get("kind") not in KINDS:
            f.append(Finding("error", "bad_enum", f"{where} kind '{s.get('kind')}' not allowed"))
        if not (s.get("name") or "").strip():
            f.append(Finding("error", "missing_field", f"{where} has no name"))
        _check_sources(s, where, f)
        lat, lon = s.get("lat"), s.get("lon")
        if (lat is None) != (lon is None):
            f.append(Finding("error", "half_coords", f"{where} has only one of lat/lon"))
        elif lat is not None:
            if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                f.append(Finding("error", "coords_range", f"{where} coordinates out of range"))
            q = s.get("coords_quality")
            if q not in COORDS_QUALITY:
                f.append(Finding("error", "bad_enum", f"{where} coords_quality '{q}' not one of {sorted(COORDS_QUALITY)}"))
            elif q == "estimate":
                f.append(Finding("final_blocker", "estimated_coords", f"{where} coordinates are an estimate"))
            if s.get("kind") in ("intake", "well_field") and q != "published":
                f.append(Finding("error", "private_pin", f"{where} pins an intake or well the utility didn't publish"))

    # sellers
    seen = set()
    for b in p.get("buys_water_from") or []:
        sid = b.get("pwsid", "")
        where = f"buys_water_from {sid or b.get('name') or '?'}"
        if not sid:
            f.append(Finding("check_blocker", "seller_no_pwsid", f"{where} has no PWSID"))
        if sid == pid:
            f.append(Finding("error", "self_seller", f"{where} points at itself"))
        if sid and sid in seen:
            f.append(Finding("error", "dupe_seller", f"{where} listed twice"))
        if sid:
            seen.add(sid)
        if b.get("share_type") not in SHARE_TYPES:
            f.append(Finding("error", "bad_enum", f"{where} share_type '{b.get('share_type')}' not one of {sorted(SHARE_TYPES)}"))
        dv = b.get("delivered")
        if dv is not None:
            okv = {"fluoride": {"yes", "no", "partly"}, "potable_reuse": REUSE - {"unknown"},
                   "filtered": {"yes", "no", "partly"}}
            for k, v in dv.items():
                if k == "sources":
                    continue
                if k not in okv or v not in okv[k]:
                    f.append(Finding("error", "bad_enum", f"{where} delivered.{k} '{v}' not allowed"))
            if not dv.get("sources"):
                f.append(Finding("error", "missing_source", f"{where} delivered has no sources"))
        sp = b.get("share_percent")
        if sp is not None and not (isinstance(sp, (int, float)) and 0 < sp <= 100):
            f.append(Finding("error", "bad_share", f"{where} share_percent must be 1-100 or null"))
        _check_sources(b, where, f)
        if sid and b.get("share_type") != "emergency":
            seller = packets.get(sid)
            if seller is None:
                f.append(Finding("final_blocker", "seller_missing", f"{where} has no packet yet"))
            elif seller[1] and seller[1].get("review", {}).get("status") != "final":
                f.append(Finding("final_blocker", "seller_not_final", f"{where} isn't final yet"))
    pct = [b.get("share_percent") for b in p.get("buys_water_from") or [] if b.get("share_type") in ("all", "blend")]
    if pct and all(isinstance(x, (int, float)) for x in pct) and sum(pct) > 100:
        f.append(Finding("error", "bad_share", "normal-supply shares add up to more than 100"))
    if p.get("sells_water_to"):
        f.append(Finding("warning", "sells_hand_edited", "sells_water_to is built by the merge from buyer packets; leave it out"))

    # cycle
    if find_cycle(pid, packets):
        f.append(Finding("error", "seller_cycle", "following buys_water_from loops back to this system"))

    # backups
    for b in p.get("backup_sources") or []:
        _check_sources(b, f"backup {b.get('name') or '?'}", f)

    # the three table answers
    fl = p.get("fluoride_local") or {}
    if fl.get("added") not in YES_NO_UNKNOWN | {"partly"}:
        f.append(Finding("error", "bad_enum", f"fluoride_local.added '{fl.get('added')}' not yes/no/unknown"))
    _check_sources(fl, "fluoride_local", f)
    if fl.get("added") == "unknown":
        f.append(Finding("final_blocker", "fluoride_unknown", "fluoride_local is unknown"))
    rw = p.get("recycled_water_local") or {}
    if rw.get("potable_reuse") not in REUSE:
        f.append(Finding("error", "bad_enum", f"recycled_water_local.potable_reuse '{rw.get('potable_reuse')}' not allowed"))
    _check_sources(rw, "recycled_water_local", f)
    if rw.get("potable_reuse") == "unknown":
        f.append(Finding("final_blocker", "reuse_unknown", "recycled_water_local is unknown"))
    tr = p.get("treatment_local") or {}
    if tr.get("filtered") not in YES_NO_UNKNOWN | {"n/a", "partly"}:
        f.append(Finding("error", "bad_enum", f"treatment_local.filtered '{tr.get('filtered')}' not allowed"))
    if tr.get("filtered") == "unknown":
        f.append(Finding("final_blocker", "filtered_unknown", "treatment_local.filtered is unknown"))
    _check_sources(tr, "treatment_local", f)
    for old in ("fluoride", "recycled_water", "treatment"):
        if old in p:
            f.append(Finding("error", "old_field", f"'{old}' was renamed to '{old}_local' (see DECISIONS.md)"))

    # open questions: allowed while built; checker must mark each one
    oq = [q for q in p.get("open_questions") or [] if q and q.strip()]
    if oq and status in ("checked", "final") and not p.get("review", {}).get("checker_notes"):
        f.append(Finding("check_blocker", "open_questions", "open questions left with no checker note"))

    # review fields by status
    r = p.get("review", {})
    if status in ("built", "checked", "final") and not (r.get("built_by") and r.get("built_on")):
        f.append(Finding("error", "review_fields", "built status needs built_by and built_on"))
    if status in ("checked", "final"):
        if not (r.get("checked_by") and r.get("checked_on")):
            f.append(Finding("error", "status_skip", f"status {status} but no checked_by/checked_on"))
        if r.get("checked_by") and r.get("checked_by") == r.get("built_by"):
            f.append(Finding("error", "same_bot", "the builder can't also be the checker"))
    if status == "final" and not (r.get("claude_check") and r.get("claude_checked_on")):
        f.append(Finding("error", "status_skip", "status final but no claude_check/claude_checked_on"))

    # levels that bite at the current status
    if status in ("checked", "final"):
        for x in f:
            if x.level == "check_blocker":
                x.level = "error"
    if status == "final":
        for x in f:
            if x.level == "final_blocker":
                x.level = "error"
    return f


def find_cycle(start, packets):
    seen = set()
    stack = [(start, [start])]
    while stack:
        node, trail = stack.pop()
        p = (packets.get(node) or (None, None, None))[1]
        for b in (p or {}).get("buys_water_from") or []:
            sid = b.get("pwsid")
            if not sid or b.get("share_type") == "emergency":
                continue  # emergency interconnections often run both ways
            if sid == start:
                return trail + [sid]
            if sid not in seen:
                seen.add(sid)
                stack.append((sid, trail + [sid]))
    return None

# ---------------------------------------------------------------- effective answers

def _combine_yes_no(parts):
    """parts: list of 'yes'/'no'/'unknown'. Returns yes | no | partly | unknown."""
    s = set(parts)
    if not s:
        return "unknown"
    if s == {"yes"}:
        return "yes"
    if s == {"no"}:
        return "no"
    if "yes" in s:
        return "partly"
    return "unknown"


REUSE_RANK = {"none": 0, "planned": 1, "indirect": 2, "direct": 3}


def _combine_reuse(parts):
    known = [x for x in parts if x in REUSE_RANK]
    if not parts:
        return "unknown"
    if len(known) < len(parts):  # some unknown
        top = max(known, key=REUSE_RANK.get) if known else None
        return top if top in ("indirect", "direct") else "unknown"
    return max(known, key=REUSE_RANK.get)


def effective(pid, packets, _trail=None):
    """What's in the glass at a tap of system pid.

    Returns dict: fluoride, potable_reuse, filtered (yes|no|partly|unknown style),
    plus 'from' (which systems fed the answer, with status), 'notes', 'chain' (list of
    (pwsid, step) from source to tap, following the main normal-supply seller).
    """
    _trail = (_trail or []) + [pid]
    entry = packets.get(pid)
    p = entry[1] if entry else None
    if p is None:
        return {"fluoride": "unknown", "potable_reuse": "unknown", "filtered": "unknown",
                "from": [{"pwsid": pid, "status": "missing"}],
                "notes": [f"{pid} hasn't been traced yet"], "treatment": [], "chain": []}

    notes, sources_from = [], [{"pwsid": pid, "status": p.get("review", {}).get("status")}]
    fl_local = (p.get("fluoride_local") or {}).get("added", "unknown")
    reuse_local = (p.get("recycled_water_local") or {}).get("potable_reuse", "unknown")
    filt_local = (p.get("treatment_local") or {}).get("filtered", "unknown")
    treat = [f"{p.get('system_name')}: {s}" for s in (p.get("treatment_local") or {}).get("steps", []) if s]
    has_own_source = any(s.get("kind") in ("watershed", "snowpack", "lake", "river", "reservoir", "aquifer",
                                             "well_field", "spring", "desalination", "reclaimed_water", "intake")
                         for s in p.get("chain") or [])
    normal_buys = [b for b in p.get("buys_water_from") or [] if b.get("share_type") != "emergency"]
    if normal_buys and all(b.get("share_type") == "all" for b in normal_buys):
        has_own_source = False  # buys all its water: any source steps are the seller's, repeated for the map

    parts = []  # (fluoride, reuse, filtered) for each stream of water in the glass
    if has_own_source:
        parts.append((fl_local, reuse_local, filt_local))
    seller_chain = []
    for b in p.get("buys_water_from") or []:
        sid, st = b.get("pwsid"), b.get("share_type")
        if st == "emergency":
            notes.append(f"Emergency backup water can come from {b.get('name') or sid}.")
            continue
        if sid in _trail:
            notes.append(f"Seller loop at {sid}; answer left unknown.")
            parts.append(("unknown", "unknown", "unknown"))
            continue
        e = effective(sid, packets, _trail)
        sources_from += e["from"]
        notes += e["notes"]
        treat += e["treatment"]
        if st == "seasonal":
            notes.append(f"Part of the year, water comes from {b.get('name') or sid}.")
        dv = b.get("delivered") or {}
        # a seller whose own answer is "partly" because different plants feed different buyers can
        # say, per buyer, what its water is like as delivered to this buyer (sourced in the entry)
        parts.append((dv.get("fluoride", e["fluoride"]), dv.get("potable_reuse", e["potable_reuse"]),
                      dv.get("filtered", e["filtered"])))
        if dv:
            notes.append(f"Water from {b.get('name') or sid} as delivered here: "
                         + ", ".join(f"{k} {v}" for k, v in dv.items() if k != "sources") + ".")
        if not seller_chain and st in ("all", "blend"):
            seller_chain = e["chain"]

    # local treatment of purchased water: if this system adds fluoride to what it delivers, that's every glass
    if fl_local == "yes":
        fluoride = "yes"
    else:
        fl_parts = [pt[0] for pt in parts]
        fluoride = _combine_yes_no([("yes" if x == "partly" else x) for x in fl_parts])
        if "partly" in fl_parts and fluoride == "yes":
            fluoride = "partly"
    reuse = _combine_reuse([pt[1] for pt in parts])
    filt_parts = [("yes" if x == "partly" else ("unknown" if x == "n/a" else x)) for x in (pt[2] for pt in parts)]
    if filt_local == "yes" and not has_own_source:
        filtered = "yes"  # buyer filters everything it buys
    else:
        filtered = _combine_yes_no(filt_parts)
        if "partly" in (pt[2] for pt in parts) and filtered == "yes":
            filtered = "partly"
    if not parts:
        fluoride, reuse, filtered = "unknown", "unknown", "unknown"
        notes.append(f"{p.get('system_name')} has no source or seller recorded.")

    own_chain = [(pid, s) for s in p.get("chain") or []]
    return {"fluoride": fluoride, "potable_reuse": reuse, "filtered": filtered,
            "from": sources_from, "notes": notes, "treatment": treat,
            "chain": seller_chain + own_chain}


def all_final(e):
    return all(x["status"] == "final" for x in e["from"])
