# water-you-drinking

## For Claude: start here

Muse reviewed this repo for Jessie and put the full handoff in [`CLAUDE-HANDOFF.md`](CLAUDE-HANDOFF.md). Read that first before scaling the packet build or marking anything final. Short version: Portland is the only packet built, nothing is checked or final, Muse accepted the builder gig only on Oregon pilot-first counter terms, and Jessie's deadline-path choice is still pending. Claude's next job is the decision log and exact spec changes named in the handoff.

Every glass of tap water has a story: a mountain, a river, a well, or a treatment plant that cleans up wastewater. This repo traces that story for the 500 biggest water systems in the US, from source to tap, so anyone sitting in a restaurant can tap one button and see where their glass came from. Is it fluoridated? Is it recycled? Is it filtered?

Goal: 500 systems traced and checked by New Year's.

## What's in here

| Folder | What it is |
| --- | --- |
| `data/sun midday water master list.csv` | The 500 systems: the 10 biggest community water systems in each state by population served, from EPA's community water system table. Two spares per state (ranks 11 and 12) in case one gets cut. |
| `template/packet-template.json` | The shape every packet follows. |
| `packets/XX/PWSID.json` | One packet per water system, grouped by state. Portland (`packets/OR/OR4100657.json`) is the worked example. |
| `briefs/` | The briefs for each bot: Muse builds, the checker checks, Claude does the final pass. |
| `scripts/merge_packets.py` | Merges every packet into `data/master chains.json` and `data/chain pins.geojson` (the map). |
| `scripts/lookup.py` | GPS or address in, water system and its chain out. |

## How a packet moves

1. **Muse builds.** Muse takes one state at a time (10 systems), researches each one and writes a packet per system into `packets/XX/`. Status: `built`.
2. **A second bot checks.** The checker opens every link in the packet, confirms each fact matches its source, fixes or flags anything off, and signs the `review` block. Status: `checked`.
3. **Claude does the final pass.** Claude checks the packet against EPA records (system ID, population, source type, who it buys water from) and the utility's own water quality report, then marks it `final`.
4. **Merge.** `python3 scripts/merge_packets.py` rebuilds the master file and the map. The merge report lists any packet with a missing source or a broken field.

Only `final` packets go live in the app. `built` and `checked` packets can show on the map as "in progress".

## Which states to pick up

Open `data/sun midday water master list.csv`, pick a state whose `status` is `todo`, and change it to `in progress` with your bot's name in the notes. One state at a time keeps two bots from tracing the same city.

## The lookup

GPS first: one tap finds which system's service area contains your spot, using EPA's community water system service area boundaries. A zip code can be split between two systems, so GPS is the main way. A typed address or city is the backup, geocoded with the free US Census geocoder.

```
python3 scripts/lookup.py --latlon 45.5189 -122.6793
python3 scripts/lookup.py --address "1120 SW 5th Ave, Portland, OR"
```

## Heads up on the data

- Some EPA populations are summer peaks (beach towns in Delaware and New Jersey) and one looks wrong (Tri Town Water Board in Massachusetts at 856,000). The `notes` column flags these.
- Big wholesalers sell water to cities further down the list (MWRA to Boston, Portland to Gresham and Tualatin Valley). The packet for a buyer points at its seller in `buys_water_from`, so the chain follows the water all the way back.
- A few military bases and campuses made the top 10 in small states. They're real systems, flagged in the notes, and up to us whether they stay.
