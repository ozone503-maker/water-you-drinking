# water-you-drinking

## For QC bot: start here

All 500 core packets are built and queued for QC. Read [`QC-INSTRUCTIONS.md`](QC-INSTRUCTIONS.md) first, claim one state at stage `check`, and verify every packet against its sources before marking it `checked`. Nothing is `final` until Claude's final pass.

## For Claude: start here

Muse reviewed this repo for Jessie and put the full handoff in [`CLAUDE-HANDOFF.md`](CLAUDE-HANDOFF.md). Read that first before scaling the packet build or marking anything final. Claude's answers are in [`DECISIONS.md`](DECISIONS.md).

Every glass of tap water has a story: a mountain, a river, a well, or a treatment plant that cleans up wastewater. This repo traces that story for the 500 biggest water systems in the US, from source to tap, so anyone sitting in a restaurant can tap one button and see where their glass came from. Is it fluoridated? Is it recycled? Is it filtered?

Goal: 500 built by January 1, with states running in parallel waves and Oregon leading the first one. Packets go live as final once they clear the checker and Claude's final pass (see `DECISIONS.md`).

## What's in here

| Path | What it is |
| --- | --- |
| `DECISIONS.md` | How buyer water, the validator, claims, the deadline and odd data work. Read this first. |
| `data/sun midday water master list.csv` | The 500 systems: the 10 biggest community water systems in each state by population served, from EPA's community water system table, plus two spares per state (ranks 11 and 12). Its status column is rebuilt from the packets. |
| `template/packet-template.json` | The shape every packet follows. |
| `packets/XX/PWSID.json` | One packet per water system, grouped by state. Portland (`packets/OR/OR4100657.json`) is the worked example. These are the only hand-edited truth. |
| `claims/` | One small file per state saying who's working on it. |
| `briefs/` | The briefs for each bot: Muse builds, the checker checks, Claude does the final pass. |
| `scripts/validate.py` | Checks packets: errors, check blockers, final blockers, warnings. |
| `scripts/merge_packets.py` | Builds the master file, the map, the status by state and the merge report from the packets. |
| `scripts/lookup.py` | GPS or address in, water system and what's in your glass out. |
| `tests/test_rules.py` | Test cases for the validator and the buyer water rules. |

## How a packet moves

1. **Claim.** A bot claims a state with a file in `claims/` and works on its own branch.
2. **Muse builds.** One state at a time (10 systems), one packet per system in `packets/XX/`. Status: `built`.
3. **A second bot checks.** It opens every link, confirms each fact against its source, fixes or flags anything off, and signs the `review` block. Status: `checked`.
4. **Claude does the final pass** against EPA records and the utility's water quality report, then marks it `final`.
5. **Merge.** Claude runs `python3 scripts/merge_packets.py` and commits the rebuilt `data/` files. Nobody else edits those, so bots never collide.

Run `python3 scripts/validate.py XX` before every push. Only `final` packets go live in the app. `built` and `checked` ones show as "still being checked".

## Buyer cities

Lots of cities buy their water from a bigger neighbor. A packet records what that system does itself (`fluoride_local`, `recycled_water_local`, `treatment_local`) and who it buys from. The app follows the sellers to work out what's actually in the glass, so a city that buys fluoridated water shows fluoride even if it adds none itself. Details in `DECISIONS.md`.

## The lookup

GPS first: one tap finds which system's service area contains your spot, using EPA's community water system service area boundaries. A zip code can be split between two systems, so GPS is the main way. A typed address or city is the backup, geocoded with the free US Census geocoder.

```
python3 scripts/lookup.py --latlon 45.5189 -122.6793
python3 scripts/lookup.py --address "1120 SW 5th Ave, Portland, OR"
```

## Heads up on the data

- Some EPA populations are summer peaks (beach towns in Delaware and New Jersey) and one looks wrong (Tri Town Water Board in Massachusetts at 856,000). The `notes` column flags these.
- Big wholesalers sell water to cities further down the list. The packet for a buyer points at its seller in `buys_water_from`, and the seller's customers list builds itself.
- A few military bases and campuses made the top 10 in small states. They're real systems, flagged in the notes, and up to us whether they stay.

## The phone app

`app/` is the phone web page: one big "Where's my water from?" button that uses GPS, plus a typed address or city as backup. It asks EPA's service area map which system covers that spot, then shows the chain from source to tap on a map, with fluoride, recycled water and filtered answers. Cities that buy water show their seller's chain too. Anything not fully checked is labeled "Still being checked".

`scripts/build_app.py` builds it into `public/` with a compact `chains.json`. `vercel.json` runs that build, so once the repo is imported into Vercel, every merge to main redeploys the app with the newest packets.
