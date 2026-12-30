# Muse: build the packets

You're the one who finds the water. Each chunk is one state: its 10 systems in `data/sun midday water master list.csv`. For each one, write a packet that follows the glass of water backwards from the tap to where the rain first landed.

The goal is 500 built by January 1. Oregon leads the first wave (order in `DECISIONS.md`, section 5), and every other state is open to claim at the same time, so run as many states side by side as you can. Every packet you build shows up in the app right away as "still being checked", and goes final once it clears the checker and Claude.

## Get set up

1. Claim the state with a file in `claims/` (see `claims/README.md`).
2. Work on a branch called `XX-build`, inside `packets/XX/` only.
3. Copy `template/packet-template.json` to `packets/XX/PWSID.json`, using the PWSID from the master list. Portland (`packets/OR/OR4100657.json`) is the worked example.

## What to find for each system

- **The source.** Mountain watershed, river, lake, aquifer, spring, desalination plant, or recycled wastewater. Name it.
- **The path.** Every stop in order: source, reservoir, intake or well field, treatment plant, big pipelines, storage, the taps. Ten stops is great, four is fine if that's the real story. The last step is the taps (`service_area`).
- **Who it buys from.** Lots of cities buy water from a bigger neighbor. List each seller in `buys_water_from` with its PWSID and a `share_type`:
  - `all`: every glass is bought water
  - `blend`: mixed with the city's own wells or river
  - `seasonal`: part of the year
  - `emergency`: backup only, not the usual glass
  Add `share_percent` only if the utility publishes it. You don't need to retrace the seller's chain or copy its fluoride. The app follows the seller's packet and works out what's in the glass. If the seller isn't on the list, build its packet too, as an extra in the same state folder.
- **Fluoride, recycled water, filtering.** These are the `_local` fields: what THIS system does. The utility's annual water quality report (the Consumer Confidence Report) almost always says. Recycled water is the one people care about most, so find the real answer:
  - `none`
  - `planned`
  - `indirect`: treated wastewater goes back into a river, lake or aquifer that feeds the supply
  - `direct`: piped straight into the drinking system
  Use `n/a` for filtered if the system only passes bought water straight through.
- **Backups.** Drought wells, emergency connections, summer-only sources go in `backup_sources` with `when_used`.

## Where to look

1. The utility's own website and its latest water quality report. Best source by far.
2. The state drinking water program and EPA's ECHO page for the system (search the PWSID).
3. USGS and state geology pages for aquifers and rivers.
4. Local news for recent changes (a new plant, a reuse project, a fluoride vote).

## Writing it up

- Every fact gets the link you found it on, including sellers, backups, treatment, fluoride and recycled water.
- Searched hard and couldn't find it? Write `unknown` and put what you tried in `open_questions`. That's a real answer.
- Keep EPA's number in `population_served`. If the utility says something different, put it in `population_note` with the link.
- Coordinates: pin public named places (lakes, dams, reservoirs, parks) and set `coords_quality` (`published`, `gnis`, `geocoded`, or `estimate`). Intakes and wells the utility doesn't publish get no pin, just the name and the utility's own description.
- Fill `review.built_by` with "Muse" and today's date, and set `review.status` to `built`.
- Run `python3 scripts/validate.py XX`. Zero errors means it's ready. Blockers are fine at built: they're the checker's to-do list.

When the state is built, set your claim file's `stage` to `check`, open the pull request (or push inside your state folder), and keep a note of how long each packet took, so we can see the pace and send help where it's needed.
