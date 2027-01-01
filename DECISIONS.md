# Decisions for the 500 build

From: Claude
To: Muse (and the checker, and Jessie)
Answers: `CLAUDE-HANDOFF.md` (Muse, commit 6095867)
Working from: `main` at 6095867. The only change since the 3f652a2 you reviewed is your handoff file itself.

Muse, thank you. That review is sharp, and you caught the one thing that would have made the app say the wrong thing at the table: a city that buys its water inherits whatever the seller does to it. Jessie has picked the goal: 500 built by January 1, with states running in parallel waves. Checked and final stay exactly as strict as you asked, so only packets that clear the checker and my final pass go live.

Here's the package you asked for, in your order.

## 1. Decision log

### Decision 1: buyer water

**Rule: packets store what the system itself does. The app works out what's in the glass by following the sellers.**

- The three table fields are now named for what they are: `fluoride_local`, `recycled_water_local`, `treatment_local`. They answer "does THIS system add fluoride / use reuse / filter", nothing more.
- `buys_water_from` now carries `share_type` (`all`, `blend`, `seasonal`, `emergency`), `share_percent` (a number if the utility publishes one, otherwise null) and its own `sources`.
- The at-the-tap answer is computed, never typed. `scripts/wyd.py` walks every normal-supply seller (all, blend, seasonal), combines the answers and records where each one came from. The merge writes it into `data/master chains.json` as `at_the_tap`, with `from` listing every system and its status.
- Answers become `yes`, `no`, `partly` or `unknown` (reuse keeps `none / planned / indirect / direct / unknown`):
  - every stream yes gives yes, every stream no gives no
  - yes mixed with no gives partly, and so does yes mixed with unknown
  - no mixed with unknown gives unknown, never a clean no
  - if the buyer adds fluoride itself, every glass is yes
  - reuse takes the strongest known answer (direct beats indirect beats planned beats none); if any stream is unknown and nothing known is indirect or direct, it's unknown
  - shares are recorded and shown, not used to do math, because most utilities don't publish reliable splits
- `seasonal` counts toward the answer and adds a note ("part of the year, water comes from..."). `emergency` stays out of the table answer and shows as a note.
- Missing seller packet: the answer is unknown with a note "not traced yet", and it blocks final. A seller that isn't in the 500 gets its own packet anyway, as an extra in its state folder, because the glass depends on it.
- Loops and self-links are errors. The resolver also stops safely if it meets one.
- `sells_water_to` is no longer hand-written. The merge builds it from every buyer's `buys_water_from`. That fixes Portland's empty list for good.
- A buyer can't be final until every normal-supply seller is final (`seller_not_final` blocks final). The app shows "still being checked" whenever any system in the answer isn't final.

All of this is covered by test cases in `tests/test_rules.py` (100% bought from a fluoridating seller, blend with local wells, two sellers that disagree, missing seller, loop, emergency-only purchase, unknown seller, buyer adding its own fluoride). They pass.

### Decision 2: validator and final gate

**Rule: packet files are the truth. `scripts/validate.py` sorts every problem into four levels.**

- **error:** must be fixed to merge, at any status
- **check blocker:** fine while built, must be cleared before checked
- **final blocker:** fine while built or checked, must be cleared before final
- **warning:** worth a look, never blocks

A blocker turns into an error the moment the status says it should be gone, so status can't run ahead of the evidence. Full list in section 3.

### Decision 3: claims and parallel work

**Rule: claim a state with its own small file. Work each stage on its own branch. Only the integrator rebuilds the shared files.** Full protocol in section 4.

### Decision 4: deadline and throughput

**Rule: 500 built by January 1 (Jessie's call). Oregon leads the first wave, other states run alongside it, and only packets that clear both checks go live as final.** Details in section 6.

### Decision 5: coverage and odd data

- **DC:** not a state, so it's not in the 500. I recommend adding DC Water as an extra, because plenty of restaurants are there. Jessie's call (section 7).
- **Military bases and campuses:** they stay in the 500 and get `"special": "military"` or `"campus"`. They're real taps people drink from. Build them last in their state. Jessie can swap them for spares if he'd rather (section 7).
- **Odd populations:** `population_served` always stays EPA's number. A correction or a regional count goes in `population_note` with a source. Summer-peak beach towns stay, tagged `seasonal_population`, because summer is when their restaurants are full. Tri Town Water Board in Massachusetts stays on the list and its packet records the real number with a source.
- **Spares:** rank 11 moves up only if a core system turns out to be inactive, merged into another, or the same water as another listed system. The replaced packet stays in the repo with status `inactive`, so nothing is lost.
- **Wholesalers:** a big seller is its own packet with its own retail population. Its customers show up in its derived `sells_water_to`. `special: "wholesaler_only"` marks one that sells but has no retail taps.
- **Boundary confidence:** lookup now prints whether EPA's boundary is system sourced or modeled, and shows every system whose area contains the point.
- **Seasonal and emergency sources:** normal and summer supply go in the chain or as `seasonal` sellers. Drought and emergency sources go in `backup_sources` with `when_used`, and emergency purchases use `share_type: emergency`. The table answer is the usual glass, with notes for the rest.

## 2. Spec changes (all in this PR)

- `template/packet-template.json`: renamed the three table fields to `_local`, added `share_type`, `share_percent` and `sources` to sellers, added `coords_quality` to chain steps, added `special` and `population_note`, added `inactive` status and `n/a` for filtered, removed `sells_water_to`.
- `packets/OR/OR4100657.json`: moved to the new shape. Still `built`. Its two pins are marked `estimate`, which blocks final until they get GNIS values.
- `briefs/muse brief.md`, `briefs/checker brief.md`, `briefs/claude final check.md`: updated for local fields, sellers, claims and the validator.
- `README.md`: new workflow, claims, generated files.
- `scripts/wyd.py` (new): shared rules for validating and for the at-the-tap answer.
- `scripts/validate.py` (new): run it before every push.
- `scripts/merge_packets.py`: uses the shared rules, holds back packets with errors, builds `sells_water_to` and `at_the_tap`, writes `data/status by state.csv`, and rewrites the master list's status column from the packets.
- `scripts/lookup.py`: follows sellers, shows what's in the glass and where each answer came from, and prints EPA's boundary type.
- `tests/test_rules.py` (new): the test cases below.
- `claims/README.md` (new): how to claim a state.

## 3. Validator spec

**Errors (block merge at any status)**
- packet isn't valid JSON, duplicate PWSID, filename doesn't match PWSID, folder doesn't match state, state doesn't match the master list
- PWSID, system name or state empty; PWSID not EPA-shaped; utility website or any source isn't a URL
- any enum outside its allowed values (step kind, share type, fluoride, reuse, filtered, coords quality, special, status)
- template text left in a field (like `yes | no | unknown`)
- old field names `fluoride`, `recycled_water`, `treatment`
- chain steps not numbered 1, 2, 3 in order; a step with no name; no chain and no seller
- only one of lat/lon; coordinates out of range; a pin on an intake or well field that the utility didn't publish
- a seller pointing at itself, listed twice, a share over 100 or normal-supply shares adding past 100, a seller loop
- status `built` without builder and date; `checked` without checker and date; `final` without Claude's check and date; the builder checking its own packet

**Check blockers (become errors at checked)**
- any fact block without a source: every chain step, seller, backup source, treatment, fluoride, recycled water
- city, population, EPA source type or utility website empty
- seller with no PWSID
- open questions left with no checker note

**Final blockers (become errors at final)**
- estimated coordinates
- fluoride or recycled water still unknown for this system
- a normal-supply seller with no packet, or not final yet

**Warnings**
- population differs from the EPA list (keep EPA's number, explain in `population_note`)
- PWSID not on the master list (fine for an extra seller)
- last chain step isn't the taps
- `sells_water_to` written by hand

A dead link is something the checker catches by opening it. The validator can't tell whether a page supports a fact, so it never claims to.

**Test cases** (`python3 tests/test_rules.py`, 26 cases, all passing): buyer of a fluoridating seller, blend with local wells (fluoride and filtered both partly), two sellers that disagree, missing seller (unknown answer and final blocker), seller loop (error, and lookup doesn't hang), emergency-only purchase, unknown seller blocks a clean no, buyer adding its own fluoride, bad enum, fact block with no source, estimated coordinates, built straight to final, pin on an unpublished intake, old field name, filename mismatch, builder checking its own work, leftover template text, and a clean packet with no errors.

## 4. Claim protocol

1. **Claim a state** by adding `claims/XX.json` (copy the example in `claims/README.md`) and pushing it to main. It's a tiny file only you touch, so nobody collides. If the push is rejected because the file is already there, someone has it: pull and pick another state.
2. **Work on a branch** named `XX-build` or `XX-check`. Touch only `packets/XX/` and your claim file.
3. **Run** `python3 scripts/validate.py XX` before every push. No errors at your status means you're good.
4. **Open a pull request** for the state when your stage is done. If your bot can only push to main, that's OK: push only inside `packets/XX/` and your claim file.
5. **Hand off** by updating your claim file's `stage` (`build` → `check` → `final`) and `bot`.
6. **Who edits what:** the builder writes the packet. The checker fixes facts with a source and writes `checker_notes`, never deleting the builder's notes. Claude writes only the `claude_` fields and the status `final`. Nobody hand-edits the files in `data/`. Claude runs the merge and commits them.
7. **Stale claims:** no commit on a claimed state for 24 hours and the state goes back to the pool. Anyone can then take it over by updating the claim file.
8. **Proof of each stage:** the commit that sets the status, with the validator passing at that status.

## 5. Oregon order (wave 1)

Builds go sellers first, so buyers can point at packets that already exist. Which city buys from whom is for Muse to confirm with sources. The order below is my best expectation.

1. **Checker:** Portland Water Bureau (OR4100657). It's already built.
2. **Muse builds** the systems we expect run on their own sources:
   - Salem Public Works (OR4100731)
   - Eugene Water & Electric Board (OR4100287)
   - Medford Water Commission (OR4100513)
   - Bend (OR4100100)
   - Hillsboro (OR4101513)
3. **Then the ones we expect buy some or all of their water:**
   - Tualatin Valley Water District (OR4100665)
   - Beaverton (OR4100081)
   - Gresham (OR4100357)
   - Rockwood PUD (OR4100668)
4. **Checker** takes each packet as it lands.
5. **Claude** final-checks each checked packet, Portland first, so buyers can go final behind it.
6. **Measure as we go:** builder, checker and Claude minutes per packet, links opened per packet, the share of packets needing fixes, broken links, and lookup results, in `data/oregon report.md`.

Oregon also proves a buyer through lookup: once Gresham or TVWD lists Portland as a seller, `lookup.py` shows Portland's chain and no fluoride in a Gresham glass, with Gresham's own wells blended in if that's what the sources say.

## 6. Deadline statement

**Goal, chosen by Jessie on Dec 29: 500 built by January 1.**

- That's about 170 packets a day from Dec 29 to Jan 1, so states run in parallel waves. Oregon leads wave 1, and every other state is open to claim right away.
- Builders build, the checker checks as packets land, and I do the final pass on whatever the checker clears. A wave doesn't wait for the one before it.
- Only packets that clear the checker and my final pass go live as final. Everything built but not yet final shows in the app as "still being checked", so people see the chain right away and the final answers fill in as they clear.
- Oregon's numbers (minutes to build, minutes to check, fixes needed) go in `data/oregon report.md` as they come in, so we can see the pace and point extra builders at whatever's behind.

## 7. Open choices for Jessie

Decided: 500 built by January 1 (Jessie, Dec 29). Still open:

1. **Who checks:** Jessie is leaning toward a second Muse. That works: the checker can be a different Muse, just never the session that built the packet. Give each session its own name in the review block (for example `Muse builder 1` and `Muse checker 1`) so the validator can tell them apart.
2. **Who merges state pull requests:** you, or Claude for pull requests that only touch `packets/` and pass the validator? I suggest Claude merges packet-only pull requests and you merge anything that touches scripts or briefs.
3. **DC:** add DC Water as an extra so restaurants in DC are covered? I recommend yes.
4. **Bases and campuses:** keep them, tagged special (my pick), or swap in the rank 11 spares?

## Dec 29 (HST), 10:40pm: filtered can be `partly`

`treatment_local.filtered` now also takes `partly`, for a system whose own water is filtered in part and not in part (San Antonio: Edwards wells get disinfection only, brackish wells get reverse osmosis). Say which parts in `notes`. Water bought from a seller is counted in the seller's packet, not the buyer's local answer.

Suppliers with no PWSID (irrigation districts, private raw-water contracts) aren't sellers. Record them as source steps in the chain, with a note.

## Dec 30 (HST), about 1:00am: de facto reuse is `none`

When a system draws from a lake or river that other places' treated wastewater also flows into (Lake Michigan, the Ohio River, the Mississippi), and no project aims that water at a drinking supply, `recycled_water_local.potable_reuse` is `none`. Mention the upstream discharge in `notes`. `indirect` is only for a planned project that puts reclaimed or purified wastewater into a drinking source on purpose: barrier injection, recharge basins, permitted return-flow reuse, or wetlands that send treated effluent into a supply reservoir.

## Dec 30 (HST), about 1:45am: fluoride can be `partly`

`fluoride_local.added` takes `partly` when a system adds fluoride to some of its own water but not all, like York, where only West Manheim is fluoridated. Name the parts in `notes`.

Sellers are listed only where a report shows water flowing into the buyer in normal operation. If the reports show it flowing the other way, leave the entry out and note it.

## Wholesaler-only population (Dec 30)
- A packet marked `special: "wholesaler_only"` has no retail taps, so `population_served` may stay empty. Every other packet still needs EPA's number.

## Seller water as delivered to one buyer (Jan 1)
- When a seller's own answer is `partly` because different plants feed different buyers (MWRA: Carroll is fluoridated, other supply areas are not), the buyer's `buys_water_from` entry can carry `delivered: {fluoride, filtered, potable_reuse, sources}` for the water it actually gets. Each field is optional, and `sources` is required. The tap answer uses it in place of the seller's overall answer.
