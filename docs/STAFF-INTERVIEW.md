# What MCFB staff told us — Dec 12, ~noon

Source: Moses's conversation with Montgomery County Food Bank staff (Otter transcript, speakers unlabeled, partly cut off). The raw transcript isn't committed. Staff are referred to by role, not name. Quotes are lightly cleaned, so don't attribute one to a named person.

## Answers to our questions
| We asked | They said | What it means for the build |
|---|---|---|
| Owner: who runs it every morning? | **Not answered.** The person we asked said "not me" and talked about drivers and routing instead. | Still open. Ask who handles retail sourcing and calls partners about deli and ready-made food. |
| Pounds per household: when is it too much? | **No fixed number.** Each agency knows its own traffic and orders to match. MCFB measures food as **1 meal = 1.2 lb**, and a separate study on how much to give per person is underway. | **Don't hard-code a pounds cap.** Show pounds as meals per expected household (lb ÷ 1.2 ÷ households) in the reason, and flag big ones for staff. |
| Is 3 days left the right cutoff? | **"Crazy cutoff" for ready-made food.** A deli sandwich has about 48 hours, and they think in hours. Bread has more wiggle room. | Ready-made and deli go to the top. The window depends on the category, not one 3-day rule. |
| Truck cutoff time | Not answered. Regular orders: portal → pick ticket → out the door next day. Short-life food today: staff call partners they know and deliver right away. | — |
| Email or text? | **Email is the default, but "text is rapid fire."** Their ideal: a text with a link, the partner claims it, first to claim gets it ("like a flash sale"). | Drafts should be short enough for a text, and end with "first to claim gets it." A claim link is the "what's next". |

## The insight that matters most: "quick-flip" partners
- "Only certain agencies have the capacity to flip it quick." Partners with one or two distributions a month "aren't in the game."
- "You really have to segment out our 95 agencies to think of who are the 10." The quick flippers are walk-in pantries open most days, drive-throughs, and partners distributing several times a week (for example Tue/Thu/Sat), ideally with cold storage.
- MCFB is "begging more agencies" to take ready-made food.
- **Checked against our data:** in the next 7 days, 12 partners distribute 3+ times, 19 twice, 51 once, and 13 not at all. That's about the "10" they described.
- **Build:** rank partners by how many distributions they have in the next 7 days, ahead of "distributes soonest". This is the staff's own mental model, written down.

## Other things they told us
- **Intake is a mystery box.** They don't know what's coming until the truck is opened; retail fills big bins (Gaylords). "200 deli sandwiches at the bottom of a bin of bread." Pallets are usually broken down and sorted by the end of the day. → Our input, the post-sort pallet export, is the right point to act. Re-running when new food is sorted is a real need.
- **Volume is up:** HEB pickups went from 2 to 5 days a week, Costco 2–3. Short-life food arrives "sometimes daily," and more around holidays and events.
- **Routing is someone else's project.** MCFB staff are already building fleet route optimization, and the fleet operator plans routes. Not all trucks are refrigerated. → Confirms we stay out of routing.
- **Transparency is required:** MCFB gets poundage credit, so "we need that speed, but we still need the transparency." No back door off the dock. → The approved-offers CSV is also the record of what went where.
- **KPI:** save food, and track what couldn't be saved and where it went: produce rescue, pig farmers, wolf sanctuaries, compost, landfill. "The goal is for every food to have purpose." "Have that dumpster be as empty as possible."
- **The long-term goal** is moving ready-made food from store to agency directly, skipping the warehouse. → A good "what we'd build next."
- **Same-day ready-made food is in scope:** "a bolt-on," and growing.
- **Matching by need is real:** pet food goes to a senior center serving apartment complexes where they know people have pets. → Future: match category to partner type.

## Lines for the demo (attribute to "food bank staff")
- "Deli sandwiches sit on our dock for a week at a time. They're gone. We miss them."
- "We need that speed, but we still need the transparency."
- "The goal is for every food to have purpose."
- "The KPI is to have that dumpster be as empty as possible."
