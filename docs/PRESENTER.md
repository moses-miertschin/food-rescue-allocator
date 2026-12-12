# Presenter study guide — Moses

Built from: the live app (version **3:00 PM**, read-only check at ~3:05), the code on GitHub (John `c811de6`, Alex `5c5fb9e`; **nothing newer pushed yet**), and the staff interview ([STAFF-INTERVIEW.md](STAFF-INTERVIEW.md)).
Deadlines: **record by 3:00 · submit by 3:30** (https://forms.gle/TWQzDJJZhM32Wtwo8) · finalists demo live at 4:00 (3 min show, 2 min questions).

---

## 1. The pitch in 30 seconds (memorize this)
> Every morning, the food bank's Retail Sourcing team finds bread, produce and deli food that will go bad in a day or two, and tries to place it by memory and phone calls. Their own staff told us only about 10 of their 95 partners can "flip it quick." Our tool reads the warehouse export they already have, puts the most urgent food first, and suggests the partners who hand out food most often this week, with the reason for each. Staff approve, offers go out as short texts, and every pound stays on the record. Nothing goes into their warehouse system, and a person decides every time.

## 2. Who it's for (say it in the demo)
- **The Retail Sourcing Coordinator:** the person who places short-life food each morning today, from memory, by phone.
- **The warehouse lead**, who has no Claude, gets a printed sheet.
- **Owner name: still TODO.** If you get a name before recording, say it. Otherwise say "built for the Retail Sourcing Coordinator."

## 3. The app, screen by screen
| Screen | What it does | What to say |
|---|---|---|
| **Number row (top)** | One row of boxes: **Food saved today** (lbs checked out, said yes or claimed), **Dumpster (at risk) %** with a mini pie (share of at-risk lbs with no taker yet), **Claimed / offered** with a mini pie. Restart Demo and version at top right | "Their goal, in their words: every food has a purpose. Watch this number go down." |
| **Morning list** | Pallets with 0–3 days left, most urgent first, ready-made food first within a day. Color edge by days left (red today, orange 1, yellow 2, gray 3); a row turns green when a partner says yes. Checked-out pallets leave the list ("Show checked-out pallets" brings them back) | "Most urgent first, and why, in plain words." |
| **Suggested partners** (per pallet) | Up to 3 partners, each with reasons: distributes today, **"hands out food 5 times this week, so it can move short-life food fast"**, said yes to same-day offers, has a cooler. **Profile** button per partner | "Their best coordinator's knowledge, written down." |
| **Cart → Draft Message** | Tick a partner per pallet; the floating cart totals pallets, cases and lbs per partner and flags one over its most food per delivery. **Draft Message** drafts the offers and scrolls to them. Nothing is checked out yet | "Staff choose. Nothing leaves without a person." |
| **Draft offers** | Claude writes a short offer per partner (or a call script); every number is checked against the data; Yes/No links. **Partner accepted** button: staff press it when the partner says yes, and the pallets are checked out to them and counted in Food saved | "Claude writes the words. Plain rules do every number. When they say yes, one click and it's on the record." |
| **Same Day Saver** | Prepared food (salads, sandwiches, lunch boxes) texted to every partner who can take it today; first to claim wins | "Their own flash-sale idea: text is rapid fire." |
| **Claim page** | What a partner sees from the text: the food, and a form to claim it | "One tap, no phone tag." |
| **Donor offers / `/donate`** | A donor posts surplus food with photos; staff move it into Same Day Saver | Only if asked. It's extra scope |
| **Staff check first** | Past-date pallets, **never offered**: a food-safety call for staff | "Food safety stays with staff." |
| **Warehouse sheet** | Printable: what to pull, from which rack, for whom | "The warehouse has no Claude, so they get paper." |
| **Download list (CSV)** | The record | "Every pound on the record: their transparency rule." |

## 4. How the matching works (know this cold, because judges ask)
**Which food goes first**
1. Past its date → **Staff check first**; never offered.
2. 0–3 days left → **Morning list**, fewest days first; ready-made and deli first within the same day.

**Which partner is suggested.** A partner must:
- have the **right storage** (cooler for refrigerated, freezer for frozen),
- **hand out food before the food runs out** (within 2 days),
- **not have said "no"** to same-day offers.

Then they're ranked by:
1. **How often they hand out food this week** (the quick-flip rule, from staff),
2. a **truck already going there** or a **dock pickup**,
3. **said yes** to same-day offers (before "call first", before unknown),
4. **earliest distribution**, then **most households**.

A partner drops down once it's full: storage room, or its most food per delivery.

**Where Claude is used:** only to write the offer message. It gets pallet IDs, items, pounds, days left and a partner ID, **no names of people**. If Claude is slow or down, a standard template is used.

## 5. Numbers you can say (all checked)
| Number | Source |
|---|---|
| 309 pallets in the morning export | Sample data |
| About 35 need to move in 0–3 days; 13 past date go to staff | Live app |
| 95 partners; **12 hand out food 3+ times this week**, 51 only once | Calendar, checked by us |
| Staff: "about 10" partners can flip it quick | Interview |
| 1 meal = 1.2 lb (how MCFB counts food) | Interview |
| Deli sandwich: about 48 hours | Interview |
| HEB pickups went from 2 to 5 days a week | Interview |

**Don't say:** "it reduces waste by X%" (not measured), "daily" (staff and team heard different things), or any number from the "Food saved today" or "Dumpster %" counters **as a result**. They're demo counts (see section 7).

## 6. Staff quotes cleared for use (say "food bank staff told us")
- "For a ready-made deli sandwich, I have 48 hours."
- "Only certain agencies have the capacity to flip it quick."
- "Text is rapid fire."
- "We need that speed, but we still need the transparency."
- "Where do I patch it into the community?"
- **Not cleared:** "keep the dumpster as empty as possible" (speaker unclear). Ask staff first, or say "their goal is for every food to have a purpose" (cleared).

## 7. What's real and what's faked (you must say some of this; judges reward honesty)
**Real:** the matching on the food bank's own sample exports; reasons; Claude drafts with number checks; printout; CSV; quick-flip ranking.
**Faked or invented for the demo:**
- All data is the food bank's invented sample; "today" is fixed at Fri 12/11.
- **Same Day Saver lots and partner profiles were invented by our team**, not by the food bank.
- **Partner replies are simulated:** in the demo, staff press **Partner accepted** to stand in for a partner's yes. (The old shortcut where every draft counted as a YES was removed at 2:50.)
- Nothing is actually sent: Send only logs it; staff send from their own phone or email.
- The 60 lb per household rule is **our placeholder**; MCFB has no such number.
- "Food saved today" and "Dumpster %" are demo counters, not measured waste. **Dumpster % = share of today's at-risk pounds (0–3 days left; past-date pallets left out, staff decide those) that has no taker yet.** It only moves because we click; never present it as a result.
- Reply and claim links only work while the demo computer is online.

**One-line version for the video:** "It runs on the food bank's sample data; the same-day lots, partner profiles and replies are simulated for this demo, and nothing is actually sent."

## 8. The 90-second video: ONE path
**Full word-for-word script with screen cues: [PITCH-SCRIPT.md](PITCH-SCRIPT.md). It replaces the table below.**
Judges: "a plain thing that works beats a polished thing that doesn't." Show one path; don't tour every tab.

| Time | Show | Say |
|---|---|---|
| 0:00–0:08 | Title or app top bar | "We're [team], Problem 1: near-date food, for the Montgomery County Food Bank." |
| 0:08–0:25 | The input CSV for 3 seconds, then the Morning list | "Every morning the Retail Sourcing Coordinator has to place food with a day or two left, by memory and phone calls. Staff told us: 'For a ready-made deli sandwich, I have 48 hours.'" |
| 0:25–0:45 | Top row (deli), its suggested partners and reasons | "Our tool puts the most urgent food first and suggests partners who can actually move it. Staff told us only about 10 of 95 can 'flip it quick'; this one hands out food 5 times this week and has a cooler." |
| 0:45–1:05 | Tick the partner → **Draft Message** → the Claude draft → **Partner accepted** → row leaves the list, Food saved goes up, Dumpster % goes down | "Staff choose. Claude writes a short offer; plain rules do every number, nothing is sent without a person. When the partner says yes, it's on the record." |
| 1:05–1:15 | Same Day Saver → Text → the claim page | "Prepared food goes out by text, their own idea, 'text is rapid fire', and the first partner to claim it gets it." |
| 1:15–1:25 | Warehouse sheet or CSV | "The warehouse gets paper, and every pound stays on the record." |
| 1:25–1:30 | Back to the top bar | "Built for the Retail Sourcing Coordinator. Next: real partner replies and measured waste. Sample data; replies simulated." |

## 9. Live finals (3 minutes + 2 minutes of questions)
Same path as the video, slower: (1) problem with a staff quote, 30 s; (2) Morning list and reasons, 60 s; (3) approve → draft, 30 s; (4) Same Day Saver claim, 30 s; (5) what's real and what's next, 30 s.

## 10. Likely questions: short answers
| Question | Answer |
|---|---|
| Who owns this at the food bank? | "The Retail Sourcing Coordinator. [Name, if confirmed.] They run it each morning from the export they already pull." |
| Why not optimize routes? | "Staff told us they're already building route optimization. We do the step before: which partner gets the food." |
| Why not just use Too Good To Go or MealConnect? | "Staff said: don't rebuild what exists, plug in. Ours works from their own warehouse export and keeps every pound on their record." |
| How do you pick the partner? | "Storage fits, hands out food before it spoils, hasn't said no; then who hands out food most often this week. Their staff's own rule." |
| Where is Claude? Is it making decisions? | "No. Plain rules do every number and match, so it's the same every time and testable. Claude only writes the message, and we check its numbers." |
| What about food safety? | "Past-date food is never offered; it goes to a staff check. Food-safety calls stay with staff." |
| Does it write into Primarius? | "No. It reads their export and hands back a CSV, drafts and a printout." |
| What's faked? | Section 7, one line. |
| Privacy? | "Partner IDs and totals only; no names go to Claude. Records about neighbors stay out entirely." |
| What would it take to use Monday? | "The morning export dropped in a folder, a computer with Claude, and real same-day answers from partners." |
| How do you know it works? | "Automated tests on the rules, and we checked the quick-flip rule against their calendar: 12 partners hand out food 3+ times this week, close to the 10 staff described." |

## 11. Before you record (checklist)
- [ ] **John pushes the 3:00 version to GitHub** (last push 1:47), and Moses merges it to `main`. The repo link in the form must show what's in the video.
- [x] ~~Ask John how Dumpster % is calculated~~ (answered in the 2:15 version notes, see section 7). The demo-YES shortcut is gone.
- [ ] **Press Restart Demo right before recording.** At ~3:05 the live app already had 10 pallets checked out, 7,352 lbs "saved" and an extra lot (NEW-1) from someone clicking. Tell teammates not to click the live app while you record: checkouts are shared, not per browser.
- [ ] Record on one computer, with notifications off.
- [ ] Use only the claim page's made-up details. No real names or numbers on screen.
- [ ] The public link shows in the claim and reply links. **Turn Tailscale Funnel off after recording.**
- [ ] Do 2 timed rehearsals; keep a backup take.
- [ ] Fill in the team name and members in the README.
- [ ] Submit by 3:15; resubmit until 3:30 if needed.
