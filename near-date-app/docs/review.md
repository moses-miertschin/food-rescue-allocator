# Review: Track 03, Near-date food (official problem 1)

Reviewed on 12/12/2026 at 11:00 AM, against the official repo in `00-shared/official-repo/`. No code or data was changed. Real Claude was not called. Nothing was posted to the running app.

Labels: [observed] I ran it or saw it on the running app. [read] I saw it in a file. [assumed] my judgment, not checked.

## 1. Summary

The app does the brief's main job well: from the real sample pallet export it builds a ranked morning list (35 pallets to move, 13 past date set aside for staff, 15 date warnings), suggests partners with plain reasons, lets staff tick one partner per pallet, drafts offers, and prints a warehouse sheet [observed]. All 36 tests pass and every hard limit in the brief is respected: nothing writes to Primarius, past-date food is never offered, and Claude gets only IDs and totals [observed, read]. It is close to demo-ready. The gaps are about submitting, not building: there is no public repo (no git remote), the README has placeholder team names, there is no demo video yet, and the server holds one shared set of ticks for everyone, so a teammate's Start over or draft changes what others see [observed, read]. With about 4.5 hours left, fix the submission items first and record the video on a machine nobody else is using.

## 2. Brief requirements checklist (problems/1-near-date-food.md)

| Requirement | Status | Evidence | Note |
|---|---|---|---|
| Who: Retail Sourcing Coordinator, Sourcing and Procurement manager, Operations and Inventory, Transportation, Programs | Met | README.md "Who it's for" [read] | Built for the coordinator; warehouse lead gets paper; trucks shown for the Transportation Supervisor. Programs staff not addressed directly. |
| Ask 1: each morning, which pallets are closest to their date | Met | /api/list returns 35 to move, soonest first; first row PID487706 deli meals, "use today (label date 12/11/2026)" [observed]; nearfood.py:164-184 [read] | Says whether days left came from a label or a shelf-life guess (nearfood.py:76-79). |
| Ask 1: which partners could use them (distributes in 2 days, cooler/freezer, truck coming) | Met | nearfood.py:117-161 [read]; PID487623 bread suggests P-033, P-086, P-085 [observed] | Matches the demo script's checked picks [observed]. 1 pallet has no match and says so [observed]. |
| Ask 2: partner hears about a same-day offer and says yes without phone calls | Partly | Drafts end with "reply YES with the pallet IDs" (nearfood.py:253-257) [read] | Replies are not captured; staff read them in their own inbox. Honest in README [read]. |
| Ask 3: a dependable system for bread and fruit | Partly | Same rules every morning (nearfood.py) [read] | The list is repeatable, but there is no written step-by-step process for bread and fruit. |
| In: warehouse pallet list (export) | Met | sample-data/p1_inventory_on_hand.csv, byte-identical to official (cmp) [observed] | 309 pallets [observed]. |
| In: partner list with storage | Met | shared_partners.csv identical [observed]; cooler/freezer/room used nearfood.py:133-154 [read] | |
| In: distribution calendar | Met | shared_distribution_calendar.csv identical [observed]; cancelled ones skipped nearfood.py:126 [read] | |
| In: store pickup log | Missing | p1_store_pickups_week.csv not loaded (nearfood.py:13-22) [read] | Spec lists it as out of scope. Fine for one flow, but say so in the demo. |
| Out: short ranked offer list a staff member approves | Met | Radio ticks per pallet, "Not yet" default (index.html:116-117) [read]; server rejects partners that were not suggested (nearfood.py:201-202) [read] | |
| Out: message drafts staff send | Met | One draft per partner, call script for "call first" partners (nearfood.py:213, app.py:85-98) [read]; real Claude drafts in about 6.5 s per pr.md [read, not re-run] | Number check with template fallback (app.py:92-98) [read]. |
| Who runs it: office staff with Claude; warehouse leads get a printout | Met | /sheet returns a print page with pulls by rack, do-not-ship list, oldest-first warnings [observed] | Currently shows "No pallets approved yet" because nobody has drafted [observed]. |
| Can't change: nothing writes into Primarius | Met | No write paths anywhere; only reads sample-data (nearfood.py:29-38) [read] | |
| Can't change: data arrives as exports, not live | Met | CSV files only [read] | |
| Can't change: food safety and final "where it goes" stay with staff | Met | Past-date pallets go to "staff check first", never matched (nearfood.py:168, 192-200) [read]; staff tick the partner [read] | |
| Start: the morning list | Met | see above [observed] | |
| Start: the match | Met | see above [observed] | |
| Start: the offer | Met | see above [read] | |
| Start: the date problem (sorted boxes, oldest first) | Met | nearfood.py:94-108 [read]; 15 date warnings on the live list [observed] | |
| Start: the printout | Met | /sheet [observed] | |
| Start: no-code design for bread and fruit | Missing | not built [read] | Out of scope by choice (spec.md). |
| Surplus to Houston Food Bank / other food banks | Missing | Only a hint in the no-match text (nearfood.py:181-182) [read] | Not asked as a build item. |
| Meal Connect entry is not to be built | Met | Out of scope in spec.md and GLOSSARY.md [read] | Correctly left out. |
| "Not known yet" questions for staff | Met | grill.md questions 1 to 6 [read] | Includes waste today and which date Primarius uses. |

## 3. "Make it plug in" rules (README.md)

| Rule | Status | Evidence | Note |
|---|---|---|---|
| 1. Start from an export that exists | Met | Four official CSVs, unchanged [observed] | |
| 2. Hand back something usable on Monday | Partly | CSV download works (/list.csv, 200, attachment) [observed]; drafts and print sheet [read, observed] | "Today" is hard-coded to 2026-12-11 (app.py:27). A real Monday export would be matched against the wrong day's calendar and trucks. One line to change, but say so. |
| 3. Acknowledge the constraints | Met | CLAUDE.md "Hard limits", README "What's real and what's faked" [read] | |
| 4. A person checks before anything goes out | Met | Nothing is sent; drafts are editable text boxes with Copy (index.html:130-133) [read] | |
| 5. Know who runs it | Met | Coordinator on screen, warehouse lead on paper [read, observed] | |
| 6. Use IDs, not names | Met | Claude prompt holds partner ID, partner type, pallet IDs, item names, counts (nearfood.py:238-242) [read]; partner "label" column never loaded [read] | No people's names or neighbor records anywhere [read]. |
| 7. Name the owner | Partly | README names the Retail Sourcing Coordinator as owner [read] | A role, not a named person. grill.md asks staff to confirm. Get a staff member in the room to say "yes, that's us" and quote it. |
| 8. Show input and output | Partly | Banner names the export and time (index.html:72) [read] | The demo script never shows the input CSV itself. Add a 3-second shot of the export file in a spreadsheet. |

## 4. Judging criteria (JUDGING.md)

| Area | Likely score [assumed] | Strengths | Risks |
|---|---|---|---|
| Impact | 4 of 5 | Real morning job, real sample exports, clear owner, output staff can use (list, drafts, paper) [read] | Fixed "today" date; no measure of waste saved; partner replies not captured. |
| Works | 4 of 5 | Full path ran on the live app, 36 tests pass [observed]; template fallback if Claude fails [read] | Shared state and single-threaded server can break a live demo if teammates use it at the same time (section 6). |
| Scale | 3 of 5 | Clear "what next" (reply link, waste tally) and a list of what the food bank must provide [read] | Needs a daily export dropped in by hand and a date change; nothing yet for many users. |
| Innovation | 3 of 5 | Date-trap warning for sorted boxes is a sharp, specific insight; Claude kept to wording while rules do numbers, with a number check [read] | Ranked list plus drafted email is a common pattern; other teams on problem 1 may show something similar. |

Tie-break is Impact, so the demo should end on the coordinator and the bread that did not get thrown out [assumed].

## 5. Submission checklist (SUBMITTING.md, TEAM-README-TEMPLATE.md)

| Item | Status | Evidence |
|---|---|---|
| Team name | Missing | README.md line 3 is "[team name]" [read] |
| Team members, full names | Missing | README "Team" is "[Name], [what you did]" [read] |
| Which problem | Done | "Near-date food" [read] |
| Public GitHub repo, everything pushed | Missing | Git repo exists on branch `official-data`, working tree clean, but no remote set [observed] |
| README from template | Done, except team | All template sections present and filled [read]. The provenance line at the bottom is fine to keep or drop. |
| What it does, who it's for | Done | README [read] |
| What's real and what's faked | Done | README section is specific and honest [read] |
| Demo video (about 90 s, link anyone can open) | Missing | Script ready (docs/demo-script.md), no video file or link found [observed, assumed] |
| Live link (optional) | Not needed | Server listens on 127.0.0.1 only [observed]. Better to skip, see section 6. |
| OK to share publicly (yes or no) | Missing | Team decision on the form [assumed] |
| No API keys anywhere, including history | Likely done | App uses `claude -p` on the subscription, no key in code (app.py:33-46) [read]. History not scanned [assumed]. Run a quick search before pushing. |
| No real personal data | Done | Only the food bank's invented sample files [observed] |
| Form submitted early, then updated | Missing | Form at https://forms.gle/TWQzDJJZhM32Wtwo8 [read] |
| Repo opens for someone not signed in | Missing | Depends on the public repo [assumed] |

No answer key exists for problem 1 (data/answer-keys/ has only p4a and p4b files) [observed], so there is no score to report.

## 6. Bugs and risks (most serious first)

1. **One shared set of ticks for everyone; Start over resets all users.** [read] app.py:55, 110, 163-165. The server keeps one list of approved pallets in memory. If a teammate presses Start over (the demo script tells you to press it first, demo-script.md line 3) while you are recording, your warehouse sheet empties. If a teammate drafts their own ticks, /sheet and /list.csv now show their pallets, not yours. Today the server listens on 127.0.0.1 only and no tunnel points to port 8703 [observed], so this only bites people on the same Mac. If anyone puts it on a public link, every visitor shares one state. Fix: record the demo on a second copy on another port, or do not share a public link.
2. **The whole app freezes while Claude writes.** [read] app.py:108-109, 238. The server answers one request at a time, and drafting waits on `claude -p` (about 6 s each per pr.md, up to 60 s timeout per call). With more than 4 partners, calls run in a second batch, so a bad case is 2 minutes. During that time every other page load, including a teammate's, hangs. In a live demo, a slow Claude means a frozen screen for up to a minute before the template kicks in. Keep the live demo to 2 partners, as the script does.
3. **"Today" is fixed at 12/11/2026.** [read] app.py:27. Correct for the sample, but a staff member who drops in Monday's export gets matches against Friday's calendar and trucks with no warning. Say so in the README "What the food bank would need" section.
4. **The number check only catches digits.** [read] nearfood.py:260-265. If Claude writes "thirty-six cases" or "two days" wrongly, it passes. It also rejects harmless forms like "7:00" when the facts say "07:00", which just falls back to the template [assumed]. Low risk for the demo; mention "staff read every draft" (true).
5. **Claude latency and availability.** [read] claude-p-headless.md: about 6 s on 12/09. On a busy event Wi-Fi it may be slower; the fallback is good and labeled "Standard wording" (index.html:131) [read]. Risk is a long pause, not a failure.
6. **Privacy: low risk, done right.** [read] Only pallet IDs, item names, counts, days left, partner ID and partner type go to Claude (nearfood.py:238-242). Claude runs with no user settings and from a temp folder (app.py:37-39), so no personal notes leak in. No people's names are in any loaded file. Nothing to fix.
7. **Store pickup log unused.** [read] A judge reading the brief may ask why. One sentence in the demo covers it.
8. **Page reload loses ticks on screen but not on the server.** [read] index.html:116 re-renders with "Not yet", while /sheet still shows the last drafted pallets. Could confuse someone in the demo. Minor.

## 7. Top 5 fixes for the remaining hours (smallest first)

1. **Fill in team name and members in README.md** (5 min).
2. **Add two honest lines to README:** "today" is fixed to 12/11/2026 and must be changed for a new export; the store pickup log is not used (5 min).
3. **Create the public GitHub repo and push** `official-data` (search history for keys first), then check it opens signed out (15 min).
4. **Record the demo video on a private copy** (for example a second checkout on another port, or with teammates off the app), add a 3-second shot of the input CSV, and end on the coordinator (40 min with two takes).
5. **Submit the form now, update it at the end** with the video link and the public-sharing answer (10 min).

## 8. Open questions for food bank staff (from grill.md, trimmed)

1. Is the Retail Sourcing Coordinator the right owner, and who by name?
2. Which date does Primarius use for "oldest first": received date, donation date or label?
3. Who clears a past-date pallet, and are frozen best-by dates handled differently?
4. Is "hands out food within 2 days" the right window? Do mobile markets take near-date food?
5. Email or text for same-day offers, and what is the cut-off for a yes to make today's truck?
6. How much short-life food goes to waste today?

Generated by claude-opus-5-5 · effort default · 2026-12-12 11:00 AM (CST)
