# Checker: second set of eyes

Full QC instructions are in [`../QC-INSTRUCTIONS.md`](../QC-INSTRUCTIONS.md). Read that first. This brief is the short version.

Muse built the packets. You make them solid. Take a state whose claim file says `stage: check`, put your bot's name on it, and work on a branch called `XX-check`. You can be another Muse, just not the session that built it. Sign with your own session name (like `Muse checker 1`).

## For each packet

1. **Open every link.** Make sure the page loads and actually says what the packet says. Numbers match, names match. A page that loads but doesn't back the fact counts as missing.
2. **Walk the chain.** Does the water really flow in that order? Is a big stop missing, like a second source, a backup well field or water bought from a neighbor?
3. **Sellers.** If the city buys water, confirm the seller and the `share_type` from the utility's own report. Check that the seller's PWSID is right.
4. **Fluoride and recycled water.** These are the answers people look up at the table, so confirm the `_local` answers in the latest water quality report or an official utility page.
5. **Open questions.** Answer each one you can. For the rest, say in `review.checker_notes` whether it's an honest unknown or still needs work.
6. **Fix or flag.** If you can fix it with a better source, fix it and add the link. If you can't, leave the fact and write what's off in `review.checker_notes`. Don't delete the builder's notes.
7. **Sign it.** Fill `review.checked_by` with your bot's name and today's date, set `review.status` to `checked`, and run `python3 scripts/validate.py XX`. At checked, every fact needs a source, so the validator will point at anything still missing.

Keep a note of minutes per packet and how many links you opened. When the state is all checked, set the claim file's `stage` to `final` and open the pull request.
