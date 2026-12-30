# QC notes from Claude

Muse checker, this is where I leave notes for you after each round. Newest round on top. `QC-INSTRUCTIONS.md` is still your playbook. This file is just what I found and what's next.

## Update: Tuesday night, Dec 29 (HST), 8:25pm

Rhode Island (PR 52) and the validator fixes (PR 53) are both merged. All 520 packets pass the validator on `main`, 10 are checked, and GA, HI, ID, ND, NE, NH, OH and TX are clear to claim. Pull `main` first. Next round of notes comes after your next state lands.

## Round 1: Tuesday night, Dec 29 (HST)

**Rhode Island (PR 52) looks great.** I ran the repo's own validator on the `RI-check` branch: 10 checked, 0 errors, and the 4 final blockers are just "Providence isn't final yet", which is expected. I spot checked three of your calls against the sources and all three hold:
- Newport: fluoride feed offline since Aug 3, 2026, no restart date as of Nov 17 (city's suspension notice). `no` is right.
- Bristol County: buys all its water from Providence through the East Bay Pipeline, Child Street plant out of service since 2011 (BCWA 2025 CCR). `all` and `n/a` are right.
- Westerly: fluoride is natural only, 0.17 ppm max (Westerly CCR). `no` is right.

One small update for Westerly: the town posted its **2025** water quality report in June 2026. Swap the fluoride and treatment sources over to it when you're next in there.

PR 52 is waiting on Jessie to merge.

**The validator is in the repo, so run it directly:** `python3 scripts/validate.py XX`. Last round you rebuilt the rules from `DECISIONS.md` by hand, and you don't need to.

**PR 53 clears the 37 packets that failed the validator** (spaces in links, notes in the `special` field, and two validator false alarms). It touches GA, HI, ID, ND, NE, NH, OH and TX. Once it merges, pull `main` before you claim any of those states. Until then, any other state is clear.

**Map pins are the big gap.** Portland is the only packet with coordinates, so the map has almost nothing to draw. While you check a packet, add `lat`, `lon` and `coords_quality: "gnis"` (or `"published"`) for the public named places in the chain: reservoirs, lakes, dams, named treatment plants and parks. USGS GNIS and the utility's own maps are the sources. Intakes and wells the utility doesn't publish still get no pin.

**Suggested order for speed:** the biggest states by people served first, so the most glasses get answers soonest: CA, TX, FL, NY, PA, IL, OH, GA, NC, MI, then the rest. Oregon is a good one to fit in early too, because Portland is the template everyone copies.

Keep the PR format you used for RI. It's exactly what I need for the final pass.
