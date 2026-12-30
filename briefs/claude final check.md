# Claude: final pass

For each `checked` packet, sellers first:

1. Match the PWSID, name, population and source type to EPA's community water system table, and the service area to EPA's service area boundaries.
2. Confirm `buys_water_from` against EPA's buyer and seller table (Water_System_Boundaries table 2) and the utility's own report.
3. Re-check the fluoride and recycled water answers against the latest water quality report.
4. Spot check three other links.
5. Confirm every pin is `published`, `gnis` or `geocoded`, not an estimate.
6. Write what was checked in `review.claude_check`, the date in `review.claude_checked_on`, and set `review.status` to `final`. Anything that doesn't hold up goes back to the checker with a note, and the status stays `checked`.
7. Run `python3 scripts/validate.py XX` (zero errors at final), then `python3 scripts/merge_packets.py`, and commit the rebuilt `data/` files. Only Claude commits those.
8. Run `python3 scripts/lookup.py --pwsid PWSID` for every buyer and make sure the at-the-tap answer reads right.

`review.claude_check` says what was actually opened. If an answer rests on the checker's cited evidence and not on a source you reopened yourself, say so. A packet goes final only after at least its fluoride and reuse answers have been checked against a source you opened in that pass.
