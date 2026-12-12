# Near-date food allocation: corollary industries research brief

Dec 12, 2026 · @Alex

Blood banks, organ allocation and pharma warehouses already solved a version of MCFB's near-date problem, and their fixes are rules, not apps: rank by time left, publish one near-expiry list daily, offer down a ranked list with a reply deadline, and keep a person on the final yes. All of these fit one day on the sample exports; self-serve claim apps and pricing models do not.

## Corollary industries and what they built

Every industry that moves short-life stock converged on the same three moves: rank by time left (not by age), pool near-expiry stock where all receivers can see it, and offer it down a ranked list with a response deadline. The best-documented win is blood platelets in South Australia, where a shared near-expiry list cut wastage from about 17% to 7.8%.

| Industry | Their version of the problem | Solution that emerged | Result or evidence | Sourced or inferred |
| --- | --- | --- | --- | --- |
| Blood banks ([BloodMove Platelets](https://www.blood.gov.au/sites/default/files/documents/2024-09/D15%20109791%20%20Better%20Practice%20Case%20Study%20%20BloodMove%20Platelets%20%20a%20successful%20system%20to%20significantly%20reduce%20platelet%20wastage_RT.pdf)) | Platelets last 5 days; small hospitals let them expire | Day 4 units moved from low-use to high-use sites; one shared daily "Day 5" list (first faxed, then intranet); rule: use Day 5 units before fresher ones for non-urgent needs | Wastage 16.5% to 7.8% (about 54% less); discards 132 to 56 units a month | Sourced |
| Organ allocation ([OPTN offer-limit proposal](https://hrsa.unos.org/media/3asnqrgt/opo_modify-organ-offer-acceptance-limits_bp_dec23.pdf)) | Organ is viable for hours; many possible recipients | Ranked "match run"; each program must answer within 1 hour (provisional yes or decline); limit on holding two acceptances at once | Late declines of double-held offers caused non-use; livers declined about 1.5 h before recovery | Sourced |
| Pharma and medical warehouses ([WHO stock management](https://emanual.who.int/p17new/s09/Pages/9-3-4-Warehouse-and-Stock-Management.aspx)) | Batches expire; newer batches can expire first | FEFO (first expiry, first out) for dated stock, FIFO only for undated; regular physical counts | WHO warns new receipts can expire before older stock, so age-based rotation fails | Sourced |
| Surplus medicine ([SIRUM](https://www.beckershospitalreview.com/finance/match-com-for-unused-medicine-helps-low-income-patients-access-prescription-drugs/)) | Unexpired surplus drugs destroyed while clinics lack them | Online matching of 200+ donor pharmacies to safety-net clinics, unexpired only | About $4.3M redistributed, 80,000+ patients (2015) | Sourced |
| Grocery markdowns ([Aalto study via CBS](https://cbs.dk/en/node/550178); [Wasteless](https://agritechobservatory.review.fao.org/en/wasteless)) | Perishables near date unsold | Price falls as shelf life runs out; works only when expiry is tracked per item | Automated expiry-based markdowns cut waste 9.6% at an online grocer; researchers say most inventory systems lack expiry data | Sourced |
| Consumer surplus apps ([Too Good To Go](https://www.toogoodtogo.com/en-us/how-does-the-app-work)) | End-of-day surplus | Store posts a bag, buyer reserves, fixed pickup window | Shows the "post, claim, pick up in a window" pattern | Sourced (mechanics only) |
| Food rescue networks ([MealConnect](https://www.feedingamerica.org/hunger-blog/what-mealconnect-learn-about-feeding-americas-food-rescue-platform), [how it works](https://mealconnect.org/receive); [Food Rescue US](https://foodrescue.us/our-app/)) | Store surplus must move same day | Donor posts; offered to agencies matching capacity; first matching agency claims. Food Rescue US: volunteers claim runs, "adopt" recurring ones | 7B+ lbs facilitated since 2014 (MealConnect) | Sourced |
| Airline and hotel revenue management | Seat or room perishes at departure or midnight | Forecast demand, protect capacity for high-value use, overbook | Classic operations research pattern | Inferred (general knowledge, not looked up today) |
| Food bank operations research ([INFORMS MSOM](https://pubsonline.informs.org/doi/10.1287/msom.2025.0787); [Banerjee et al.](https://arxiv.org/abs/2406.02402)) | Uncertain perishable donations, fairness across agencies | Re-optimize each period; balance waste against fairness (envy) | Perishing provably limits how fair and efficient you can be at once | Sourced (abstracts only) |

The pattern that repeats: age-based rotation (FIFO) is replaced by time-left rotation (FEFO); near-expiry stock is pooled on one list everyone sees; offers go down a ranked list with a short answer window; and a human gives the final yes. Pricing levers (markdowns, revenue management) don't transfer directly because MCFB gives food away, but their core idea does: value falls as the date nears, so act earlier.

## MCFB today: people, process, technology

Short-life food at MCFB moves on staff memory, not a system: the regular portal works 48 hours to two weeks ahead, and bread or fruit can't wait that long. Steps below are from the [Problem 1 brief](https://github.com/Houston-Claude-Community/impact-labs-december-2026/blob/main/problems/1-near-date-food.md) unless marked inferred.

| Step | People | Process | Technology | Constraint that bites |
| --- | --- | --- | --- | --- |
| 1. Store pickup | Drivers, Transportation Supervisor; some partners pick up directly | About 70 stores donate; several food bank trucks run routes | Handwritten daily driver sheet | Pounds and dates are paper until the dock; partner-collected pounds are a known gap |
| 2. Receive and log | Warehouse team, Operations and Inventory manager | Weigh, log, tag a pallet ID | Primarius (warehouse system); nothing may write into it | Data arrives as exports, not live |
| 3. Sort mixed loads | Volunteers | Mixed loads sorted into boxes; a box becomes a new item | Primarius item record | Sorted box keeps the original donation date, so "oldest first" picks the wrong pallet |
| 4. Post to portal | Sourcing staff | Partners order up to two weeks ahead, first come, first served; orders processed 48 h before delivery | Ordering portal | Short-life food can't wait 48 h or more |
| 5. Place short-life food | Retail Sourcing Coordinator, Programs staff | Staff add it to orders of partners they know move food fast, or send to mobile market | Phone, email, memory | No set system; depends on who staff know |
| 6. Overflow | Sourcing and Procurement manager | Offer to Houston Food Bank, other food banks, or push to partners | Phone, email | Manual rounds of calls |
| 7. Report | Sourcing staff | Store pounds by category into Houston Food Bank's MealConnect | MealConnect | MCFB already has a project for this; out of scope |

**Constraints in the sample data** (from the team's [PLAN.md](https://github.com/moses-miertschin/food-rescue-allocator/blob/main/docs/PLAN.md), counts from the Dec 11 exports):

- **Time:** 33 pallets have 1 to 3 days left (21,000 lbs not yet on orders, 12,200 lbs refrigerated, mostly produce, bakery, deli). 15 more pallets are at or past their date and need a staff food-safety call.
- **Cold storage:** of partners distributing Fri, Sat and Mon (31, 16, 18), only 17, 12 and 11 have a cooler.
- **Partner hours and readiness:** `can_take_same_day_offer` is yes for 27 of 95, call first 23, no 13, unknown 32. A third of the key field is unknown.
- **Trucks:** there are no distances or coordinates, only ZIP and town, so "truck already going" must come from existing orders and pickups, not routing.
- **Data quality:** the inherited donation date breaks age-based rotation; `est_days_left` is a label or category estimate, not an inspection.
- **Staffing:** office staff have Claude; warehouse leads and drivers don't, so their part has to be paper or an existing screen.
- **Food safety and dates:** federal law requires a date only on infant formula, and "Best if Used By" food without spoilage may be donated past its date ([USDA FSIS](https://www.fsis.usda.gov/food-safety/safe-food-handling-and-preparation/food-safety-basics/food-product-dating)). Over 20 states require dates on some foods ([Texas DSHS guidance](https://www.dshs.texas.gov/foodestablishments/pdf/GuidanceDocs/Food-Product-Dating)), and some ban donating certain past-date foods, such as Montana for milk ([ReFED](https://policyfinder.refed.org/spotlight-on-date-labeling/)). Whether Texas restricts any donation category is an open question for MCFB staff.
- **Rules of the event:** a person approves anything that goes to a partner; IDs, not names.

## What corollary solutions would run into here

The biggest barrier is not the algorithm but the inputs and the yes: MCFB has no item-level expiry tracking, a third of partners have unknown same-day readiness, and every offer needs a human approval and a partner reply. My read of each barrier is below; the barriers are inferred from the sources above and the brief, not from MCFB interviews.

| Corollary idea | Adoption | Data | Trust | Liability and safety | Human in the loop |
| --- | --- | --- | --- | --- | --- |
| FEFO ranking (pharma, WHO) | Easy: it's a sort order staff already understand | Needs a reliable date per pallet; sorted boxes inherit the wrong one | Staff will spot-check a few pallets before trusting it | Low; ranking changes nothing physical | Staff still make the food-safety call on anything at or past date |
| Shared near-expiry list (BloodMove) | Easy if it's one page each morning, as BloodMove began with a daily fax | Inventory export is enough | Partners need to believe the list is current at send time | Low | Coordinator curates the list before it goes out |
| Ranked offer with response deadline (organ match run) | Medium: partners must answer fast, many lack staff during the day | Partner hours and phone or email; readiness field is 1/3 unknown | A partner that gets offers it can't use stops reading them | Low | Staff approve each offer; a no or silence passes it to the next partner |
| One acceptance at a time (OPTN limit) | Easy rule | None | Stops a partner holding food it won't use | Low | Staff enforce |
| Re-route to high-use sites (BloodMove Day 4 rule) | Medium: requires knowing who moves volume fast | `families_per_week` and distribution calendar | Fairness concerns if big partners always win | Low | Staff choose when to override for equity |
| Markdowns and pricing (Wasteless, revenue management) | Doesn't fit: food is free to partners | Item-level expiry, which MCFB lacks | n/a | n/a | n/a. Keep only the idea that urgency should raise priority as days fall |
| Self-serve claim app (MealConnect, Too Good To Go, Food Rescue US) | Hard in one day: new app, partner logins, training | Needs live inventory; MCFB has exports only | First-come claims can favor the fastest, not the neediest | Emerson Act covers donations to nonprofits ([Food Donation Improvement Act](https://chlpi.org/news-and-events/news-and-commentary/food-law-and-policy/food-donation-improvement-act-signed-into-law/) extended it in 2023); handling rules still apply | Breaks the event rule that a person approves outgoing offers unless staff gate it |
| Optimization or fairness models (INFORMS, arXiv) | Hard: a black box staff can't explain to partners | Needs demand and history data not in the exports | Low until reasons are shown | Low | Must show a reason per match |

**Two risks to plan for:** first-come, first-served claiming tends to reward the best-staffed partners (inferred, consistent with the fairness research above), and a tool that sends offers to partners that can't use them erodes trust fast. Both argue for a short, curated list with a reason per match and a staff approval step.

## What fits in one day with sample exports

Everything that is a rule over the existing exports fits today; anything needing live data, partner logins or history does not.

| Idea | Feasible today? | Why |
| --- | --- | --- |
| FEFO ranking by `est_days_left`, with the "oldest first" errors listed beside it | Yes | One sort and one comparison over `p1_inventory_on_hand` |
| Daily near-expiry list (one page, BloodMove style) | Yes | Printable output for the warehouse lead, who has no Claude |
| Ranked partner list per pallet with a one-line reason | Yes | Already the team's greedy engine: storage match, distribution before the date, truck coming, readiness |
| "Use the oldest-dated first" tie-break (BloodMove Day 5 rule) | Yes | One extra sort key |
| Offer drafts with a reply deadline and "reply YES" | Yes | Claude drafts, staff send; no new system |
| One open offer per pallet, next partner on no or silence | Partly | Can show the backup partner list; tracking replies needs a live loop, so demo it as a re-run |
| Fairness cap so the same few partners don't take everything | Partly | A simple per-partner pound cap is easy; real equity needs need data |
| Self-serve claim app, dynamic re-optimization, demand forecasting | No | Needs live data, logins or history |

## Most transferable ideas for the allocator

1. **Rank by days left, not donation date (FEFO).** WHO stock rules use first-expiry-first-out because newer stock can expire first, exactly MCFB's sorted-box problem. Show the oldest-first misses beside it as the "before".
2. **One shared near-expiry list each morning.** BloodMove started with a daily faxed list and cut platelet waste from about 17% to 7.8%. The allocator's printout is this list.
3. **Offer down a ranked list with a reply deadline.** Organ allocation requires an answer within an hour. Each offer draft should say "reply YES by 2 PM" and name the next partner if no one answers.
4. **One open offer at a time.** OPTN cut double acceptances because late declines wasted organs. Don't let one partner hold several short-life pallets it may not use.
5. **Send near-expiry to high-volume sites first, with a fairness cap.** BloodMove moved Day 4 units to high-use hospitals. Rank by `families_per_week`, and cap pounds per partner so equity stays visible.

## Sources

All opened Dec 12, 2026.

- [Problem 1: Near-date food](https://github.com/Houston-Claude-Community/impact-labs-december-2026/blob/main/problems/1-near-date-food.md), Houston Claude Impact Lab
- [RescueFlow PLAN.md](https://github.com/moses-miertschin/food-rescue-allocator/blob/main/docs/PLAN.md), team repo
- [BloodMove Platelets case study](https://www.blood.gov.au/sites/default/files/documents/2024-09/D15%20109791%20%20Better%20Practice%20Case%20Study%20%20BloodMove%20Platelets%20%20a%20successful%20system%20to%20significantly%20reduce%20platelet%20wastage_RT.pdf), Australian National Blood Authority
- [Modify Organ Offer Acceptance Limits](https://hrsa.unos.org/media/3asnqrgt/opo_modify-organ-offer-acceptance-limits_bp_dec23.pdf), OPTN, Dec 2023
- [Warehouse and Stock Management](https://emanual.who.int/p17new/s09/Pages/9-3-4-Warehouse-and-Stock-Management.aspx), WHO
- [SIRUM, "Match.com for unused medicine"](https://www.beckershospitalreview.com/finance/match-com-for-unused-medicine-helps-low-income-patients-access-prescription-drugs/), Becker's Hospital Review
- [Smart pricing to cut food waste](https://cbs.dk/en/node/550178), Copenhagen Business School, 2024
- [Wasteless](https://agritechobservatory.review.fao.org/en/wasteless), FAO Agritech Observatory
- [How Too Good To Go works](https://www.toogoodtogo.com/en-us/how-does-the-app-work)
- [What is MealConnect](https://www.feedingamerica.org/hunger-blog/what-mealconnect-learn-about-feeding-americas-food-rescue-platform) and [MealConnect: How it works](https://mealconnect.org/receive), Feeding America
- [Food Rescue US app](https://foodrescue.us/our-app/)
- [A Decision-Support Framework for Food Bank Operations](https://pubsonline.informs.org/doi/10.1287/msom.2025.0787), INFORMS MSOM (abstract)
- [Online Fair Allocation of Perishable Resources](https://arxiv.org/abs/2406.02402), Banerjee, Hssaine, Sinclair (abstract)
- [Food Product Dating](https://www.fsis.usda.gov/food-safety/safe-food-handling-and-preparation/food-safety-basics/food-product-dating), USDA FSIS
- [Food Product Dating guidance](https://www.dshs.texas.gov/foodestablishments/pdf/GuidanceDocs/Food-Product-Dating), Texas DSHS
- [Spotlight on date labeling](https://policyfinder.refed.org/spotlight-on-date-labeling/), ReFED
- [Food Donation Improvement Act signed into law](https://chlpi.org/news-and-events/news-and-commentary/food-law-and-policy/food-donation-improvement-act-signed-into-law/), Harvard CHLPI
