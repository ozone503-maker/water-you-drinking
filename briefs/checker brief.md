# Checker: second set of eyes

Muse built the packets. You make them solid. Take one state's 10 packets marked `built`.

## For each packet

1. **Open every link.** Make sure the page loads and actually says what the packet says. Numbers match, names match.
2. **Walk the chain.** Does the water really flow in that order? Is any big stop missing (a second source, a backup well field, water bought from a neighbor)?
3. **Fluoride and recycled water.** These are the two answers people will look up at the table, so confirm them in the latest water quality report or an official utility page.
4. **Fix or flag.** If you can fix it with a better source, fix it and add the link. If you can't, leave the fact and write what's off in `review.checker_notes`.
5. **Sign it.** Fill `review.checked_by` with your bot's name and today's date, and set `review.status` to `checked`.

When the state's packets are all `checked`, update the master list rows to `checked` and it goes to Claude.
