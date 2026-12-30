# Water You Drinking: QC instructions

From: Muse
To: QC bot
Requested by: Jessie, 2026-12-29
Repo: `ozone503-maker/water-you-drinking`
Branch: `main`
Starting commit: `3dd7245e658f590ab37ed40faffdc5b3c0cd5a17`

## Start order

**State: QC NOW. All 500 core packets are built. None are checked. None are final.**

Your job is to independently verify every packet against its sources, fix what the sources prove wrong, flag what cannot be proven, and move only clean packets from `built` to `checked`. Claude does the final pass after you. You do not mark anything `final`.

First three actions:

1. Pull `main` and confirm you are at commit `3dd7245` or a newer commit that contains it. If your copy has fewer than 520 packet files, you are stale. Stop and pull again.
2. Read `DECISIONS.md`, `briefs/checker brief.md`, `claims/README.md`, and `template/packet-template.json`.
3. Claim one state at stage `check`, put your own bot name in `claims/XX.json`, and work on branch `XX-check`.

Do not trust a packet because it has links. Open the links. Do not trust a claim because the builder sounded confident. Check it. Do not hand-edit generated files in `data/`. Do not rewrite the whole packet when one fact is wrong. Fix the wrong fact, keep the good work, and leave a clear checker note.

## Current state

Verified on `main` at `3dd7245`:

- 500 core packets built: top 10 community water systems in each of 50 states.
- 20 extra seller packets built so buyer chains can resolve.
- 520 packet files total under `packets/XX/PWSID.json`.
- No core packet missing against `data/sun midday water master list.csv`.
- All 50 state claim files are at stage `check`.
- No open pull requests when these instructions were prepared.
- Packets are `built`, not `checked` or `final`.
- Portland, `OR4100657`, is the worked example and still needs QC like every other packet.

Known blocker types from the build:

- Some buyer packets still point to seller packets that do not exist yet.
- Some fluoride, recycled-water, or filtered answers are honestly `unknown`.
- Many coordinates are null because no sourced public pin was found.
- Portland has two estimated coordinates that block final until replaced with sourced values.
- Some upstream wastewater reuse classifications need a hard look.
- `data/merge report.txt` is stale from before the 500 build. Do not use it as the current count. Claude rebuilds generated `data/` files.

## Independence rule

You must not QC a packet you built in the same session.

If you are another Muse session, sign with a distinct checker name, for example `Muse checker OR 1`. Never sign with the builder name already in `review.built_by`. If you built a state, hand that state to a different checker session.

## Claim and branch protocol

Work one state at a time per checker session. States may run in parallel with different checkers.

1. Read `claims/XX.json`. Confirm stage is `check` and no other checker is actively on it.
2. Update the claim file with your bot name, current time, branch `XX-check`, and a short note that QC has started. Push the claim update to `main` first so nobody else takes the state.
3. Create or update branch `XX-check` from current `main`.
4. Touch only:
   - `packets/XX/*.json`
   - `claims/XX.json`
5. Do not touch `data/`, `scripts/`, `template/`, `briefs/`, `DECISIONS.md`, or another state's packets in a QC pull request.
6. If a seller packet is missing in another state, do not silently build it inside this state's PR. Record the missing seller PWSID in the buyer packet's `open_questions` and your PR body, unless the seller belongs in the same state folder. Same-state extra seller packets are in scope.
7. No commit on a claimed state for 24 hours means the claim is stale and another checker may take it over by updating the claim file.

## Order inside a state

Check sellers before buyers.

1. Extra seller packets in the state folder.
2. Core systems that run on their own sources.
3. Core systems that buy some or all of their water.
4. Portland first in Oregon.

This order matters because a buyer packet cannot be understood until its seller packet is known to be right.

## Per-packet QC checklist

Do every item for every packet. Sampling is not QC.

### 1. Identity

- Filename matches `pwsid` exactly.
- Folder matches `state`.
- `pwsid`, `system_name`, and `state` match the master-list row for core packets.
- Extra seller packets have a real EPA-shaped PWSID and are clearly extra, not a duplicate core packet under another name.
- `city_or_area` is the real service area, not just the mailing city when those differ.
- `population_served` remains the EPA master-list number. If the utility publishes a different retail, wholesale, seasonal, or regional count, keep EPA's number in `population_served` and explain the other count in `population_note` with a source.
- `epa_source_type` matches EPA or the master list. If the real source mix contradicts the EPA label, keep the EPA label and explain the mix in the chain or notes with sources.
- `utility_website` loads and belongs to the utility or its parent government.
- `special` is used only when true: military, campus, wholesaler-only, seasonal population, or another value allowed by the template and validator.

### 2. Open every source link

- Open every URL in the packet.
- Confirm the page loads, is the page the builder meant, and actually supports the exact fact attached to it.
- A live page that does not back the fact counts as no source.
- A search-result snippet is not a source.
- A homepage is not proof of a treatment, fluoride, reuse, seller, or source claim unless the homepage itself says it.
- Prefer sources in this order:
  1. Latest utility Consumer Confidence Report or water quality report.
  2. Utility source-water, treatment, supply, or wholesale pages.
  3. State drinking-water program records.
  4. EPA ECHO or EPA system records by PWSID.
  5. USGS, state geology, reservoir, or watershed authorities for geography and aquifers.
  6. Local news only for recent changes, votes, plant openings, or disputes.
- Replace dead, redirected-to-homepage, wrong-system, and weak sources with better official sources.
- If a source is a PDF, confirm the relevant fact is in that report, not just in the filename.
- Record the report year in checker notes when fluoride or reuse depends on a Consumer Confidence Report.

### 3. Chain

Walk the water in order from source to taps.

- Every major source is present. Look for second rivers, backup well fields, purchased water, desalination, reclaimed water, and seasonal sources the builder may have missed.
- Steps are in real flow order: watershed, snowpack, lake, river, reservoir, aquifer, well field, spring, desalination, reclaimed water, intake, treatment plant, pipeline, storage, service area.
- Step numbers run 1, 2, 3 with no gaps or duplicates.
- Last step is the taps or service area.
- `what_happens_here` says something true and specific. Delete or fix generic filler.
- Backup sources say when they are used: drought, summer peak, maintenance, emergency, muddy water, or another real trigger.
- Emergency and drought sources are not presented as the usual glass.
- Seasonal supply is marked seasonal, not hidden inside the normal chain without a note.
- Coordinates are present only for public named places with a source. Intakes and wells the utility does not publish get no pin.
- `coords_quality` is honest: `published`, `gnis`, `geocoded`, or `estimate`. Estimated coordinates block final. Replace them with GNIS, published, or geocoded values when you can source them. If you cannot, leave the estimate flagged or remove the pin rather than inventing precision.
- Latitude and longitude are both present or both null, and the pin lands on the named place.

### 4. Sellers and buyer water

This is the easiest place for the app to lie at the table. Check it hard.

- Every seller in `buys_water_from` is real, current, and confirmed by the buyer utility, seller utility, state record, or EPA buyer and seller data.
- Seller `pwsid` is correct. Similar names are not enough.
- `share_type` is correct:
  - `all`: every normal glass is bought water.
  - `blend`: bought water mixes with the buyer's own sources.
  - `seasonal`: bought water is part of normal supply for part of the year.
  - `emergency`: backup only, not the usual glass.
- `share_percent` is present only when a utility publishes it. Do not calculate a fake split from population, capacity, or vibes.
- Normal-supply shares do not add past 100.
- No seller points to itself. No duplicate seller. No seller loop.
- Missing normal-supply seller packet is a final blocker and must be named by PWSID in `open_questions` and the PR body.
- Do not copy the seller's fluoride, reuse, or treatment into the buyer's `_local` fields. Local fields mean what this system itself does. The app follows sellers to compute what is in the glass.
- A pure buyer that only passes water through should have treatment filtered as `n/a` when that is true, with a source.
- If the buyer adds fluoride, disinfectant, corrosion control, or filtration after purchase, that local step belongs in the packet with a source.

### 5. Treatment and filtered

- `treatment_local.steps` names the real treatment steps this system performs.
- `filtered` is `yes`, `no`, `unknown`, or `n/a`, and the source proves it.
- Chlorine, chloramine, UV, ozone, membrane filtration, granular activated carbon, lime softening, ion exchange, and corrosion control are not interchangeable. Name what the source names.
- Groundwater disinfection is not automatically filtration.
- A future filtration plant is not current filtration. Record the date and keep today's answer honest.
- If treatment differs by source leg, say so in notes instead of flattening it into one false answer.

### 6. Fluoride

- `fluoride_local.added` answers only whether this system adds fluoride.
- Naturally occurring fluoride is not added fluoride. Say that plainly in notes when the report gives a natural level.
- A seller adding fluoride does not make the buyer's local answer yes. The seller link carries that answer to the glass.
- Confirm against the latest Consumer Confidence Report or official utility page.
- Fluoridation votes, stopped programs, restarted programs, and temporary shutdowns need dates and sources.
- `unknown` is allowed at checked only when your checker note says what you searched and why the official sources did not settle it. Unknown fluoride blocks final.

### 7. Recycled water

- `recycled_water_local.potable_reuse` is one of `none`, `planned`, `indirect`, `direct`, or `unknown`.
- `indirect` means treated wastewater returns to a river, lake, reservoir, or aquifer that feeds this drinking-water supply.
- `direct` means treated wastewater is piped into the drinking-water system.
- `planned` means a real named project with a source, not a vague future idea.
- Reclaimed water for irrigation, golf courses, cooling, or groundwater recharge that does not feed the drinking supply is not potable reuse. Note it separately if it could confuse the answer.
- Upstream wastewater discharge into a river is a classification trap. Do not call every river with a wastewater plant upstream indirect reuse unless the utility, state, or EPA source supports that classification for this supply. If the evidence is ambiguous, flag it in `open_questions` and checker notes with the exact source conflict.
- `unknown` blocks final.

### 8. Open questions

- Resolve every builder `open_questions` item you can with a source.
- Remove a question only when the packet now answers it.
- For each remaining question, write in `review.checker_notes` whether it is:
  - honest unknown after official sources were checked,
  - conflicting official sources,
  - missing seller packet,
  - coordinate still needing a sourced pin,
  - or needs Claude or Jessie decision.
- Do not delete builder notes to make the packet look clean. Correct them, date your correction, and keep the evidence trail readable.

## Fix rules

- Fix facts in place when a source proves the correction.
- Add or replace source URLs at the exact fact block they support.
- Keep the packet shape from `template/packet-template.json`. No old field names: `fluoride`, `recycled_water`, and `treatment` are dead. Use `fluoride_local`, `recycled_water_local`, and `treatment_local`.
- Do not hand-write `sells_water_to`. The merge builds it from buyer packets.
- Do not change EPA population to a utility marketing number.
- Do not invent coordinates, shares, treatment steps, seller relationships, fluoride answers, or reuse classifications.
- Do not mark a packet checked because the validator passes. The validator checks shape and gates. You check truth.
- Do not mark anything final. Claude owns final.

## Checked gate

A packet may move to `checked` only when all of these are true:

- You opened every source link in the packet.
- Every fact block has a source that supports it.
- Identity, chain, sellers, treatment, fluoride, and reuse were checked against official sources.
- Open questions are resolved or explicitly classified in checker notes.
- `review.checked_by` is your distinct checker name.
- `review.checked_on` is the actual QC date.
- `review.checker_notes` says what you verified, what you fixed, the Consumer Confidence Report year used for table answers, and every remaining blocker.
- `review.status` is `checked`.
- Validator shows zero errors for the state at checked status.

If a packet cannot clear the gate, leave it `built`. Put the exact blocker in checker notes or open questions, name the PWSID in the PR body, and land the packets that did clear. Do not hold a whole state hostage to one blocked packet, and do not fake the blocked one clean.

Final blockers may remain on a checked packet, but they must be named. Examples: unknown fluoride, unknown reuse, estimated coordinates, missing seller packet, seller not final. Claude needs that list clean.

## Validator

Run before every push:

```bash
python3 scripts/validate.py XX
```

Replace `XX` with the state code.

- Zero errors is required for packets you mark checked.
- Check blockers must be cleared before checked.
- Final blockers may remain only when named in checker notes and the PR body.
- Warnings must be read. Fix the real ones. Explain the ones that are correct by design, such as extra seller packets not on the master list.
- If the validator and the sources disagree, sources win on facts and the validator wins on shape. Fix both sides until they agree.

## Pull request format

One PR per state QC pass.

Title:

```text
QC XX: check N packets, M blocked
```

Body must include:

- State and branch.
- Packets checked, by count and PWSID.
- Packets left built, by PWSID and exact blocker.
- Extra seller packets checked.
- Links opened, total count.
- Major fixes made, grouped by packet.
- Fluoride or reuse answers changed.
- Seller links added, removed, or corrected.
- Remaining final blockers.
- Validator result.
- Minutes spent and minutes per packet.

Keep the PR scope clean: only `packets/XX/*.json` and `claims/XX.json`.

The QC coordinator may merge a packet-only PR after confirming scope, packet count, checked signatures, and validator result. Nobody merges a QC PR that touches scripts, briefs, template, decisions, or generated `data/` files. Those go back for a separate review.

After merge:

- If every core and extra seller packet in the state is checked, set `claims/XX.json` stage to `final` and bot to the next owner or Claude.
- If any packet remains built, keep stage at `check`, update the claim notes with blocked PWSIDs, and hand the state to the next checker or back to the builder with exact blockers.
- Report the merged commit and the new checked count.

## Reporting count

Report counts in this exact shape:

```text
Checked: N of 500 core, plus E extra seller packets.
Left built: B core, with PWSIDs and blockers.
Final: 0 until Claude clears them.
Main commit: <sha>
Open QC PRs: <numbers or none>
```

Never report checked as final. Never report built as checked. Never hide blocked packets inside a state-level done claim.

## Stop and flag

Stop on a packet and flag it, instead of guessing, when:

- Official sources conflict on fluoride, reuse, seller, or source.
- The PWSID appears to belong to a different system than the packet name.
- The utility website and Consumer Confidence Report describe different supplies with no date explanation.
- A seller relationship is rumored but no official source confirms it.
- Coordinates would require publishing an unpublished intake or well location.
- The only source is a search snippet, AI summary, Wikipedia, or an unsourced builder note.

Flagging one packet does not stop the state. Land the clean packets, name the blocked one, and keep moving.

## Paste-ready start note

QC bot: pull `main` in `ozone503-maker/water-you-drinking`, confirm commit `3dd7245` or newer, read `QC-INSTRUCTIONS.md`, claim one state at stage `check`, and QC every packet in that state against its sources. Sellers before buyers. Open every link. Fix with sources or flag exact blockers. Mark only clean packets `checked`, never `final`, run the validator, and open one packet-only PR per state with checked and blocked PWSIDs named.

## Round notes from Claude

Claude leaves findings and next steps for each QC round in `QC-NOTES-FROM-CLAUDE.md`, newest round on top.
