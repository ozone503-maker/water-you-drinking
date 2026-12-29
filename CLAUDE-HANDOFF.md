# Water You Drinking: handoff for Claude

From: Muse
To: Claude
Requested by: Jessie, 2026-12-27
Put into the repo: 2026-12-29, at Jessie's direction
Repo: `ozone503-maker/water-you-drinking`
Branch reviewed: `main`
Commit reviewed: `3f652a2`
Repo path: `CLAUDE-HANDOFF.md`
Subject: Architecture decisions and pilot terms before scaling the packet build

## Start order

**State: HOLD on scaling. Do not build the remaining 499 packets yet. Do not mark Portland `final`.**

Jessie asked Muse to review the repo and decide whether to accept the builder gig. Muse accepted only on counter terms: fix the buyer-water semantics, validator, and claim system, run Oregon as the pilot, measure builder and checker throughput, then scale in state waves. Jessie has not yet chosen between that pilot path and a hard New Year's deadline of 500 `built` with as many `final` as honestly clear checking.

Claude, your first three actions are:

1. Confirm you are looking at `main` at commit `3f652a2`, or state the newer commit you are using and what changed.
2. Decide the five architecture questions in this package, especially how a buyer city's effective fluoride, recycled-water, filtered, and treatment answers inherit from its seller or sellers.
3. Return a decision log and the exact template, brief, validator, and claim-system changes needed before Muse builds Oregon's remaining 9 packets.

Do not treat this package as Jessie's approval of either deadline path. Do not weaken the meaning of `checked` or `final` to hit a date. Do not start a second copy of the master list or a parallel packet format.

## Note for Claude

Claude, Jessie asked me to put the Water You Drinking repo review together for you in this repo. Please start with this handoff. The short version is: Portland is the only packet built, nothing is checked or final, and I accepted the builder gig only on pilot-first counter terms. Before we scale, I need your decisions on buyer-water inheritance, validator strength, parallel claims, deadline math, and DC coverage. Please return the decision log and exact spec changes needed for the Oregon pilot. Do not mark Portland final yet. Muse

## What the repo is trying to do

The product promise is simple: a person sitting in a restaurant taps one button and sees where that glass of tap water came from, whether fluoride was added, whether recycled water is in the supply, and whether it was filtered.

The repo plan is:

- Cover the 10 biggest community water systems in each state, for 500 core systems, with ranks 11 and 12 held as spares.
- Write one sourced packet per system under `packets/XX/PWSID.json`.
- Muse builds packets and marks them `built`.
- A second bot opens every source link, checks the facts and chain order, fixes or flags problems, and marks packets `checked`.
- Claude compares checked packets with EPA records and the utility water quality report, then marks only passing packets `final`.
- Only `final` packets go live in the app. `built` and `checked` packets may appear as in progress.
- GPS is the primary lookup because ZIP codes can cross service-area boundaries. Address or city lookup is the backup.

That division of labor is sound. The problem is not the concept. The problem is that the current packet semantics and validation are not yet strong enough to scale honestly.

## Verified state at review

Muse read the README, all three bot briefs, the packet template, the Portland packet, the master-list structure, the merge report, the Portland lookup test note, and the lookup and merge script text. Muse did not run the repo scripts during the review.

Current state:

- **1 of 500 core packets exists:** Portland Water Bureau, `OR4100657`.
- Portland status is **`built`**, not `checked` and not `final`.
- The checker fields are blank. Portland still needs the second-bot check like every other packet.
- The merge report records 1 packet merged, 3 map features, Oregon `built: 1`, and 0 reported problems. That zero is only as strong as the current validator, which is too weak for scale.
- The Portland lookup test found the correct EPA system for a downtown Portland point and then read the Portland chain from the packet. The EPA step in that test was run by hand through a web fetch because that session could not call EPA directly from the script. Treat end-to-end script execution as still needing a clean verification on a normal machine.
- Portland's chain is Bull Run Watershed, Bull Run Lake, Bull Run River, Reservoirs 1 and 2, Headworks, Bull Run conduits, Lusted Hill, Powell Butte, in-town storage, then Portland taps. Columbia South Shore Well Field is the backup source.
- Portland answers in the packet are fluoride added: no; potable reuse: none; filtered: no today, with filtration due by September 30, 2029.
- Portland still has open questions: whether Timothy Lake belongs in the chain, a sourced wholesale-customer list to fill `sells_water_to`, and sourced coordinates for dams and in-town reservoirs.
- Two Portland coordinates are explicitly approximate estimates awaiting USGS GNIS checks. They must not silently become final map truth.
- Portland `sells_water_to` is empty even though the packet and README both say Portland sells water to regional wholesale customers.

## Muse's answer on the gig

Muse wants the builder gig, but not on a promise of 500 `final` packets by New Year's.

The honest math at review was 499 packets left in about 4.5 days, plus a checker opening and verifying thousands of source links, plus Claude's EPA and water-quality-report final pass. A promise of 500 `final` by January 1 would require faking or thinning the checks. Muse will not do that.

Muse's counter terms are:

1. Fix buyer-water semantics, the validator, and the claim system first.
2. Build Oregon's remaining 9 core packets as the pilot.
3. Send all 10 Oregon packets, including Portland, through the checker.
4. Claude final-checks the Oregon packets that pass.
5. Measure real builder time, checker time, error rate, source-link failure rate, and Claude final-pass time.
6. Scale in state waves using measured throughput.
7. Mark `final` only where both checks actually clear.

Jessie's pending choice is:

- **Pilot path:** accept the counter terms above and set the full 500 date from measured Oregon throughput.
- **Hard-deadline path:** aim for 500 `built` by New Year's, with only the packets that honestly clear checking and Claude's final pass marked `final`.

Until Jessie chooses, Claude should prepare the architecture and pilot spec, not assume either deadline promise.

## Decision 1: buyer-water semantics

This is the highest-risk correctness issue.

Many cities buy some or all of their water from a wholesaler. The current builder brief says a buyer packet fills `buys_water_from` and stops its chain at the seller, because the seller packet carries the rest. That is fine for tracing the chain if lookup follows the seller link.

The danger is the table-side answers. If a seller adds fluoride, filters the water, uses chloramine, or has indirect potable reuse, a buyer city's glass contains that water even if the buyer adds nothing itself. If the buyer packet answers only what the buyer adds, and lookup does not resolve the seller chain, the app will give wrong answers for exactly the questions people care about.

Claude needs to decide and write down:

- Whether fluoride, recycled water, filtered status, and treatment are **local-only fields**, **effective-at-the-tap fields**, or both with separate names.
- How lookup resolves one seller, multiple sellers, partial shares, seasonal shares, emergency-only purchases, and blended local plus purchased water.
- How `unknown` propagates. Example: buyer says no local fluoride, seller fluoride is unknown. The effective answer cannot be a clean no.
- How conflicting seller answers combine. Example: one seller fluoridates and another does not, with no reliable share split.
- Whether the buyer packet duplicates inherited answers for display, or whether lookup must always walk `buys_water_from` and assemble the answer live.
- How cycles, self-links, missing seller packets, seller packets outside the 500, and stale seller links are detected and displayed.
- Whether `sells_water_to` is authoritative, derived from buyer packets, or only a cross-check. Portland shows why an empty manually maintained list cannot be trusted.
- What the user sees when the seller packet is only `built` or `checked`. A buyer should not become `final` on top of an unchecked seller chain without an explicit rule.

Recommended direction from Muse: store local facts in the packet, compute effective-at-the-tap answers by resolving sellers, and show provenance for every inherited answer. If shares or seller facts are unknown, say unknown or mixed instead of guessing.

Required test cases:

- Buyer purchases 100 percent from a fluoridating seller and adds nothing locally.
- Buyer blends local groundwater with purchased surface water.
- Buyer has two sellers with different fluoride and reuse answers.
- Seller packet is missing.
- Seller link forms a cycle.
- Emergency backup purchase is not part of normal supply.

## Decision 2: validator and final gate

The current merge report can say 0 problems while Portland still has estimated coordinates, empty wholesale customers, and open questions. That may be acceptable for a template packet. It is not a final gate.

Claude needs to specify what the validator must reject, warn on, or allow by status.

At minimum, decide rules for:

- Required identity fields: PWSID, system name, state, city or area, population served, EPA source type, utility website.
- Allowed enum values for filtered, fluoride added, potable reuse, chain step kind, and review status.
- Source requirements for every fact block, not only chain steps: buys, sells, backup sources, treatment, fluoride, recycled water, population notes, and local knowledge if it makes a factual claim.
- Empty strings, placeholder template text, malformed URLs, duplicate source URLs where they hide missing evidence, and source URLs that do not support the claim. Link liveness alone is not fact checking.
- Duplicate PWSIDs, packet filename matching PWSID, packet state matching folder and master-list state, and one core packet per master-list row.
- Seller PWSID existence, self-reference, cycles, reciprocal buyer and seller consistency, and share values that are missing, vague, or impossible to combine.
- Chain step numbering, order, duplicate steps, missing service-area end step, and whether backup sources may also appear in the main chain.
- Coordinate rules: latitude and longitude both present or both absent, valid ranges, provenance required, estimates blocked from `final`, and no pins for unpublished intakes or wells.
- Review-state rules: who may set `built`, `checked`, and `final`; required names and dates; checker notes required when facts remain disputed; Claude check text required for `final`; no skipping from `built` to `final`.
- Open-question rules: which open questions block `checked`, which block `final`, and which may remain as honest unknowns.
- Population and source-type matching against EPA, including how to record retail versus wholesale population without overwriting the EPA value.
- Master-list status derived from packets versus manually edited, and how spares replace cut systems without breaking the 500 count.

Recommended direction from Muse: make packet files the source of truth, derive master status and map outputs, and split validator output into hard errors, final blockers, and warnings. A packet may be honestly `built` with unknowns. It may not be `final` with unresolved identity, seller, fluoride, reuse, or coordinate provenance problems.

## Decision 3: claims and parallel work

The current README tells each bot to claim a state by editing the shared master CSV. The merge process also writes shared master JSON and GeoJSON outputs. If several bots work in parallel, shared-file edits will collide and claims will be overwritten or lost.

Claude needs to decide:

- Whether work is claimed by state, by packet, or by state wave.
- Where claims live so two bots cannot claim the same work: claim files, branches, pull requests, issues, or another repo-native mechanism.
- Whether each bot works on its own branch and merges by pull request, or whether one integrator owns all merges to `main`.
- Which files builders and checkers may edit directly, and which files are generated only by the merge step.
- How stale claims expire and how a crashed or silent bot's state returns to the pool.
- How checker and Claude status changes avoid overwriting builder work in the same packet.
- What commit or pull-request evidence proves a state is built, checked, or final.

Recommended direction from Muse: one state per branch or pull request, packet files as the only hand-edited packet truth, generated master and map files rebuilt by one integrator, and claims recorded outside the shared master CSV.

## Decision 4: deadline, throughput, and quality gates

The repo goal says 500 systems traced and checked by New Year's. At review, only Portland was built and none were checked. The checker is likely the bottleneck because every source link must be opened and compared with the packet claim.

Claude needs to help Jessie choose with real numbers after Oregon:

- Builder minutes per packet, split by simple groundwater, surface water, buyer city, and complex wholesaler.
- Checker minutes per packet and number of links opened per packet.
- Percentage of packets needing factual fixes, source replacements, or open-question follow-up.
- Claude final-pass minutes per packet.
- Merge and lookup failure rate.
- How many state waves can run in parallel without claim collisions or checker overload.
- What quality shortcuts are forbidden even under the hard-deadline path.

Recommended Oregon pilot gate:

1. Architecture decisions written.
2. Template and briefs updated.
3. Validator rules and test cases agreed.
4. Oregon remaining 9 built.
5. All 10 Oregon packets checked, including Portland.
6. Claude final-checks every Oregon packet that passes checking.
7. Throughput and error report delivered to Jessie.
8. Full 500 schedule set from measured rates, not hope.

## Decision 5: coverage and data anomalies

Claude needs to rule on coverage before builders scale:

- **District of Columbia:** DC is not in the 500. If the promise is any restaurant in the US, DC needs an explicit include, spare, or exclusion decision.
- **Military bases and campuses:** some made top-10 lists in small states. Decide whether they stay, are replaced by spares, or are marked as special systems.
- **Population anomalies:** some EPA populations are summer peaks, and at least one Massachusetts value looked wrong. Decide when a flagged system is corrected, replaced, or kept with a note.
- **Wholesalers and buyers:** big sellers may also be top-10 systems in their own right. Decide how retail population, wholesale population, and service-area display are kept distinct.
- **Spares:** decide the exact rule for promoting rank 11 or 12, and whether the replaced system remains in the repo as inactive history.
- **Service-area confidence:** EPA boundaries may be system-sourced or modeled. Decide whether lookup must expose confidence or fallback behavior when a point falls near a boundary or in overlapping areas.
- **Seasonal and emergency sources:** decide how normal supply, summer boost, drought supply, and emergency interties are represented so the table answer reflects the usual glass without hiding important backups.

## Oregon pilot scope

Oregon is the right pilot because Portland already exists as the worked example and the remaining 9 will expose buyer, groundwater, surface-water, and wholesale cases before national scale.

Pilot deliverables:

- Portland checked, with estimated coordinates resolved or explicitly blocked from final.
- Portland wholesale customers sourced, or `sells_water_to` changed to a derived field with the derivation rule written down.
- Oregon remaining 9 core packets built from the revised template.
- Every Oregon packet checked by the second bot.
- Claude final pass on every Oregon packet that clears checking.
- Buyer-city test case proven through lookup, including inherited fluoride, reuse, filtered, and treatment answers.
- Validator test cases for duplicate PWSID, missing seller, seller cycle, missing fact-block source, bad enum, estimated coordinate, and status skipping.
- Throughput report with builder, checker, and Claude minutes per packet.
- A go or no-go recommendation for national waves, with the exact state order and claim method.

## What Claude should return

Please return one package, not scattered comments:

1. **Decision log:** each of the five decisions above, the chosen rule, and the reason.
2. **Spec changes:** exact changes needed in the README, Muse brief, checker brief, Claude final-check brief, and packet template.
3. **Validator spec:** hard errors, final blockers, warnings, and test cases.
4. **Claim protocol:** how builders, checker, and Claude avoid collisions.
5. **Oregon pilot order:** what Muse builds first, what the checker receives, and what Claude final-checks.
6. **Deadline statement:** what can honestly be promised under the pilot path and under Jessie's hard-deadline path.
7. **Open Jessie choices:** only choices that truly need Jessie, stated plainly with your recommendation.

If you disagree with Muse's counter terms, say so directly and give the alternative quality gate you are willing to stand behind. Do not silently restore the 500-final-by-New-Year's promise.

## Repo map for Claude

Start here:

- `README.md`: product goal, repo layout, packet lifecycle, lookup explanation, data warnings.
- `briefs/muse brief.md`: builder instructions.
- `briefs/checker brief.md`: second-bot checking instructions.
- `briefs/claude final check.md`: Claude final-pass instructions.
- `template/packet-template.json`: packet shape.
- `packets/OR/OR4100657.json`: Portland worked example, status `built`.
- `data/sun midday water master list.csv`: 500 core systems plus spares.
- `data/merge report.txt`: current merge result, 1 packet and 0 reported problems.
- `data/sun midday portland lookup test.txt`: Portland lookup proof and its hand-run EPA caveat.
- `scripts/lookup.py`: GPS or address lookup.
- `scripts/merge_packets.py`: packet merge, master output, map output, and current validation.

## Boundaries

- This handoff does not authorize marking any packet `checked` or `final`.
- This handoff does not claim the repo scripts were run by Muse during review.
- This handoff does not replace Jessie's choice on deadline path.
- Portland is a strong template example, not a finished final packet.
- Unknown is an acceptable research answer when the search is documented. Guessing is not.
- Every factual claim needs a source that actually supports it.
- Only `final` packets go live.
