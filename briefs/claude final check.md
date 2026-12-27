# Claude: final pass

For each `checked` packet:

1. Match the PWSID, name, population and source type to EPA's community water system table, and the service area to EPA's service area boundaries.
2. Confirm `buys_water_from` against EPA's buyer and seller table (Water_System_Boundaries table 2) and the utility's own report.
3. Re-check fluoride and recycled water against the latest water quality report.
4. Spot check three other links.
5. Write what was checked in `review.claude_check`, the date in `review.claude_checked_on`, and set `review.status` to `final`. Anything that doesn't hold up goes back to the checker with a note.
6. Run `python3 scripts/merge_packets.py` and make sure the report shows no problems for that state.
