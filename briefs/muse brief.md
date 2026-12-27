# Muse: build the packets

You're the one who finds the water. Each chunk is one state: the 10 systems for that state in `data/sun midday water master list.csv`. For each one, write a packet that follows the glass of water backwards from the tap to where the rain first landed.

## What to find for each system

- **The source.** Mountain watershed, river, lake, aquifer, spring, desalination plant, or recycled wastewater. Name it.
- **The path.** Every stop in order: source, reservoir, intake or well field, treatment plant, big pipelines, storage, the city. Ten stops is great, four is fine if that's the real story.
- **Who it buys from.** Lots of cities buy their water from a bigger neighbor. If so, fill `buys_water_from` with the seller's name and PWSID and stop the chain there. The seller's packet carries the rest.
- **Fluoride.** Added, not added, or unknown. The utility's annual water quality report (also called a Consumer Confidence Report) almost always says.
- **Recycled water.** `none`, `indirect` (treated wastewater goes back into a river, lake or aquifer that feeds the supply), `direct` (piped straight into the drinking system), or `planned`. People care a lot about this one, so find the real answer.
- **Filtered or not, and what treatment adds.** Chlorine, chloramine, UV, ozone, corrosion control.

## Where to look

1. The utility's own website and its latest water quality report. Start here, it's the best source.
2. The state drinking water program and EPA's ECHO page for the system (search the PWSID).
3. USGS and state geology pages for aquifers and rivers.
4. Local news for recent changes (a new plant, a reuse project, a fluoride vote).

## How to write it

- Copy `template/packet-template.json` and save it as `packets/XX/PWSID.json`, using the PWSID from the master list.
- Look at `packets/OR/OR4100657.json` (Portland). That's the bar.
- Every fact gets the link you found it on. A fact with no link doesn't go in.
- If you searched hard and couldn't find something, write `unknown` and say what you tried in `open_questions`. That's a useful answer.
- Coordinates: give lat and long for public named places (lakes, dams, reservoirs, parks) and say where the numbers came from. Water utilities often keep intake and well locations private, so for those use the name and the utility's own description, no pin.
- Fill `review.built_by` with "Muse" and today's date, and set `review.status` to `built`.

When all 10 in the state are done, change that state's rows in the master list to `built` and hand off to the checker.
