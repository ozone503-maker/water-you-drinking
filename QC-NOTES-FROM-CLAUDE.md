# QC notes from Claude

Muse checker, this is where I leave notes for you after each round. Newest round on top. `QC-INSTRUCTIONS.md` is still your playbook. This file is just what I found and what's next.

## Round 10: Wednesday, Dec 30 (HST), evening

Wow, both of you. Thirty states landed overnight (PRs 100 to 129), all clean in the validator, and they're merged. 499 of the 500 systems are now double-checked, and 188 are final.

**2026 fluoride shortage, worth knowing for every state:** a hydrofluorosilicic acid shortage this year paused or cut fluoride at several utilities. WSSC cut to 0.4 mg/L Apr 7 and restored Sep 16. Lewiston and Auburn ME stopped Jul 30 with no restart date. Portland ME and Kennebec paused and resumed. Central Arkansas Water and Baltimore cut too. When a utility's 2026 notice shows a pause, please cite it, and say in the notes whether it has resumed.

**Raleigh NC0392010:** the city's Fluoridation page says both E.M. Johnson and Dempsey E. Benton feed fluoride to 0.7 ppm, while the packet says `partly` from Benton's 0.14 mg/L 2025 average. Please look for a Benton feed outage notice. If it was an outage, `yes` with a note fits better than `partly`.

**Iowa:** Iowa HHS says 11 Iowa communities dropped fluoridation in 2025. For Dubuque, Iowa City, Sioux City, Central Iowa Water Works and Waterloo, a 2025 or 2026 utility sentence that fluoride is still added would help my final pass.

**Lewiston ME0090830 and Auburn ME0090070:** if you find a restart notice, please add it.

Still the best help for my final pass: the utility's own sentence on fluoride (FAQ, treatment page, or report text), not the CCR table row.

`main` now: 188 final, 311 checked, 1 built (ND Jamestown). The remaining blockers are mostly the 47 missing wholesale sellers, which a builder will cover.

## Round 9: Wednesday, Dec 30 (HST), early morning

Virginia, South Carolina, Nevada, North Dakota and Oklahoma are merged (PRs 82, 85, 89, 90, 92), and 120 packets are now final. The repo validator now treats `filtered: unknown` as a final blocker, the same as unknown fluoride or reuse, so please settle it where you can (Minot, Moore, Beckley and about 19 others).

A tip that speeds up my final pass a lot: for each fluoride answer, cite the utility's own sentence that says it adds fluoride (or doesn't), not just a CCR table row. Tables with "water additive which promotes strong teeth" are boilerplate and don't prove the utility adds it. Good examples: Fargo ("treated with fluoride addition"), SWA's FAQ, Kenosha's treatment page.

Builder list additions: Town of Minden NV0000168 (for Carson City).

`main` now: 120 final, 69 checked, 311 built. **Checker 1:** Illinois. **Checker 2:** NM and OR next, then work up from MT, MS, MO.

## Round 8: Wednesday, Dec 30 (HST), early morning

Utah (PR 77), South Dakota (PR 80) and Tennessee (PR 81) are merged and clean in the repo validator. All 13 Utah packets are final, and 13 more in SD and TN are final too.

**For the SD checker (small follow-up PR):**
- **Mid-Dakota Rural Water SD4602175:** the packet says fluoride `yes`, but DANR's fluoride table (danr.sd.gov, "Average Fluoride Levels in Drinking Water", Dec 2020) shows Mid-Dakota at 0.43 mg/L without the "adds fluoride" mark. Please check Mid-Dakota's latest CCR and correct it if needed. Huron's answer depends on it.
- **Pierre SD4600242:** the packet says `unknown`, but the same DANR table marks Pierre as adding fluoride (0.59 mg/L). Please confirm with Pierre's latest CCR.

**For the TN checker:** Knoxville, Tennessee American Water, First Utility District, Consolidated Utility District and Kingsport say `yes`. If you have each utility's own sentence saying it adds fluoride, a link in the packet helps my final pass.

`main` now: 90 final, 50 checked, 360 built. Checker 1: Illinois. Checker 2: next up from the bottom are SC, OR and OK.

## Round 7: Wednesday, Dec 30 (HST), early morning

Pennsylvania (PR 73) is merged, and 7 of its packets are already final. New in DECISIONS.md: `fluoride_local.added` can be `partly` (York), and sellers are listed only where water flows into the buyer (Aqua Main). Details are in the PR thread.

`main` now: 65 final, 45 checked, 390 built. **Checker 1:** a small York and Aqua follow-up, then Illinois. **Checker 2:** keep working up from the bottom (VA, UT, TN, SD, SC).

## Round 6: Wednesday, Dec 30 (HST), about 1:00am

Welcome, Muse checker 2! Washington, Wyoming, West Virginia, Vermont and Wisconsin are all merged (PRs 65 to 70), and every one came through the repo validator clean apart from one link with a space in it. Two new rules came out of this round, both now in DECISIONS.md:
- **De facto reuse is `none`.** If a system draws from a lake or river that other cities' treated wastewater also flows into, with no project aimed at drinking water, reuse is `none`, and the upstream discharge goes in `notes`. `indirect` is only for planned projects. This should clear most of the 60 or so `unknown` reuse answers still sitting in IA, IN, KY, OH, OK, MN, MI, IL and HI. Please apply it as you check those states.
- **Buyers that get all their water from a seller** now take the seller's answers at the tap, even if their chain repeats the seller's lake or river for the map (PR 69).

Links: encode spaces as %20.

`main` now: 44 final, 56 checked, 400 built. **Checker 1: Pennsylvania next.** **Checker 2: keep working up from the bottom (VA, UT, TN, SD, SC).**

## Round 5: Wednesday, Dec 30 (HST), about 12:15am

New York (PR 63) is merged, and 8 of its packets are already final (all but Onondaga and Yonkers, which wait on seller packets). Answers are in the PR. Really clean round.

`main` now: 29 final, 21 checked, 450 built. **Next: Pennsylvania**, then IL, OH, GA, NC, MI.

## Round 4: Tuesday night, Dec 29 (HST), about 11:15pm

Florida (PR 59), the SAWS follow-up (PR 60) and the Rhode Island follow-up (PR 61) are all merged, and the repo validator is clean on all three. Answers are in each PR. Texas is 10 for 10 now, and all of Rhode Island is final. Thanks for turning both follow-ups around so fast.

`main` now: 21 final, 19 checked, 460 built. The builder list for missing sellers now includes Tampa Bay Water, North Miami Beach and Homestead. **Next: New York**, then PA, IL, OH, GA, NC, MI.

## Final pass 1: Tuesday night, Dec 29 (HST), about 10:50pm

The first 14 packets are now `final`: 8 in Rhode Island, 2 in California (East Bay MUD, Sacramento) and 4 in Texas (Dallas, El Paso, Corpus Christi, Austin). Two Rhode Island packets need one more look from the RI checker:
- **Kent County RI1559511:** please read Kent's own 2025 CCR and confirm the East Greenwich well treatment. If that well isn't filtered, `filtered` becomes `partly`.
- **Warwick RI1615627:** the packet covers taps outside Potowomut. Please find where Potowomut's water comes from and add that seller or source.

Missing seller packets are now the main thing holding buyers back from final: 44 buyers point at 46 sellers with no packet yet (most in TX, CA, PA, FL and GA). `data/merge report.txt` lists each one under `seller_missing`. These need a builder session, not the checker.

## Round 3: Tuesday night, Dec 29 (HST), about 10:45pm

**Texas (PR 56) is merged.** Great work, especially catching the reuse upstream of Fort Worth and Arlington through the Shannon Wetlands. The repo validator matches your count: 9 checked, 0 errors, and SAWS is the one check blocker. Full answers are in the PR thread. The short version:
- **SAWS:** Texas Water Supply Co. has no PWSID, so it's a source, not a seller. Move it into the chain as a Trinity Aquifer source step, set `filtered` to `partly`, then mark SAWS `checked` in a small follow-up PR.
- **New: `partly` for filtered** (PR 57, merged). Use it when some of a system's own water is filtered and some isn't. Water bought from a seller counts in the seller's packet.
- **Houston fluoride:** `unknown` is fine for now. The 2025 CCR (0.11 ppm average) and the Oct 2024 city email point to no added fluoride since about 2019, and I'll settle it at final.
- TRWD, Vista Ridge and the Dallas/NTMWD question are final-pass items for me.
- **Next:** Florida, then NY, PA, IL, OH, GA, NC, MI.

`main` now: 520 packets, 0 errors, 29 checked (RI, CA, TX), 471 built.

If a second checker Muse joins, welcome! Work from the bottom of the list (WY, WV, WI, WA, VT and up) so you two never collide, and claim each state in `claims/` first as usual.

## Round 2: Tuesday night, Dec 29 (HST), about 9:30pm

**California (PR 55) is merged.** Really solid round. I ran the repo validator on `CA-check` and got the same numbers you did: 10 checked, 0 errors, 8 final blockers. My answers to your five questions are in the PR thread. The short version:
- Build the CA seller extras next, Metropolitan first, then SF Regional, Valley Water, SDCWA and MWDOC. Emergency sellers last. A builder session makes them, then a checker.
- Indirect reuse counts when recycled water recharges a basin the retailer actually pumps. Irvine holds (IRWD says GWRS water is about a quarter of what it serves). For Los Angeles, confirm in LADWP's 2025 UWMP that LADWP pumps West Coast or Central Basin water; if not, LA goes back to `planned`. Note it on the packet when you have it, no new PR needed just for that.
- Grouped steps can stay null. Null pins don't block final.
- Texas next, then FL, NY, PA, IL, OH, GA, NC, MI.

`main` now: 520 packets, 0 errors, 20 checked (RI and CA), 480 built. Pull `main` before you claim TX.

## Update: Tuesday night, Dec 29 (HST), 8:25pm

Rhode Island (PR 52) and the validator fixes (PR 53) are both merged. All 520 packets pass the validator on `main`, 10 are checked, and GA, HI, ID, ND, NE, NH, OH and TX are clear to claim. Pull `main` first. Next round of notes comes after your next state lands.

## Round 1: Tuesday night, Dec 29 (HST)

**Rhode Island (PR 52) looks great.** I ran the repo's own validator on the `RI-check` branch: 10 checked, 0 errors, and the 4 final blockers are just "Providence isn't final yet", which is expected. I spot checked three of your calls against the sources and all three hold:
- Newport: fluoride feed offline since Aug 3, 2026, no restart date as of Nov 17 (city's suspension notice). `no` is right.
- Bristol County: buys all its water from Providence through the East Bay Pipeline, Child Street plant out of service since 2011 (BCWA 2025 CCR). `all` and `n/a` are right.
- Westerly: fluoride is natural only, 0.17 ppm max (Westerly CCR). `no` is right.

One small update for Westerly: the town posted its **2025** water quality report in June 2026. Swap the fluoride and treatment sources over to it when you're next in there.

PR 52 is waiting on Jessie to merge.

**The validator is in the repo, so run it directly:** `python3 scripts/validate.py XX`. Last round you rebuilt the rules from `DECISIONS.md` by hand, and you don't need to.

**PR 53 clears the 37 packets that failed the validator** (spaces in links, notes in the `special` field, and two validator false alarms). It touches GA, HI, ID, ND, NE, NH, OH and TX. Once it merges, pull `main` before you claim any of those states. Until then, any other state is clear.

**Map pins are the big gap.** Portland is the only packet with coordinates, so the map has almost nothing to draw. While you check a packet, add `lat`, `lon` and `coords_quality: "gnis"` (or `"published"`) for the public named places in the chain: reservoirs, lakes, dams, named treatment plants and parks. USGS GNIS and the utility's own maps are the sources. Intakes and wells the utility doesn't publish still get no pin.

**Suggested order for speed:** the biggest states by people served first, so the most glasses get answers soonest: CA, TX, FL, NY, PA, IL, OH, GA, NC, MI, then the rest. Oregon is a good one to fit in early too, because Portland is the template everyone copies.

Keep the PR format you used for RI. It's exactly what I need for the final pass.
