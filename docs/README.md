# Team notes — start here

Updated Dec 12, ~12:45. Read these in order. Some older docs are partly out of date; the **Status** column says what still holds.

**Presenting? Read [PRESENTER.md](PRESENTER.md):** pitch, app tour, how matching works, safe numbers and quotes, the 90-second script, and Q&A.

## Read first (current)
| # | Doc | What it is | Status |
|---|---|---|---|
| 1 | [STAFF-INTERVIEW.md](STAFF-INTERVIEW.md) | What MCFB staff told us at noon, each point tagged with who said it and how sure we are | ✅ Current, checked against the transcript. **Most important doc today.** |
| 1b | [feedback/staff-conversation-2026-12-12.md](feedback/staff-conversation-2026-12-12.md) | The full staff conversation, cleaned up and grouped by topic | ✅ The record behind #1. Read it for context |
| 2 | [feedback/near-date-app.md](feedback/near-date-app.md) | Task list for John's app (`near-date-app/` on `feat/clawclawwork-rgb`), the proposed demo | ✅ Current. Includes the staff findings |
| 3 | [KICKOFF-NOTES.md](KICKOFF-NOTES.md) | The organizers' rules, word for word (= the judging rubric) | ✅ Current |
| 4 | [DEMO.md](DEMO.md) | 90-second demo skeleton | ✅ Current skeleton. Use the "safe lines" from STAFF-INTERVIEW.md |
| 5 | [ROLES.md](ROLES.md) | Who does what | ⚠️ Mostly unclaimed. Claim yours |

## Background (useful, but parts are superseded)
| Doc | What it is | What's out of date |
|---|---|---|
| [PLAN.md](PLAN.md) | Scope, inputs, engine rules, timeline | The engine on `main` (`run.py` and `allocate.py`) is the skeleton; John's app is proposed as the demo. New rules from staff (quick-flip partners first, deli first, no pound cap) are in STAFF-INTERVIEW.md, not here yet. The timeline and rubric still hold. |
| [KICKOFF-CHANGES.md](KICKOFF-CHANGES.md) | Morning note to Abhi: problem renumbered, data overview | The "Option A or B" question is moot: John's app runs Claude through the command line. |
| [research/near-date-corollary-industries.md](research/near-date-corollary-industries.md) | Alex's research: how blood banks, organ allocation and pharmacies handle short-life stock | Holds. Its sources are linked; nobody else has checked the numbers, so cite them as "reported by". |
| [BRIEF.md](BRIEF.md) | Abhi's pre-event research brief | Background only. `../Overview.md` is an identical copy. |
| [feedback/README.md](feedback/README.md) | How the feedback folder works | Holds |

## The one-paragraph version
Every morning, after retail food is sorted, the Retail Sourcing team needs to know which pallets must go out in the next day or two, and which partners can actually hand them out fast. Staff told us only about 10 of 95 partners can "flip it quick" (our data shows 12 partners distributing 3+ times this week), that ready-made deli food has about 48 hours, and that every pound must stay on the record. Our tool reads the warehouse export, ranks what must move (deli first), suggests quick-flip partners with the reason for each, lets staff approve, and produces text-style offer drafts, a warehouse printout and a CSV record. No routing (MCFB is building that) and no auto-send.

## Open items for the whole team
- [ ] **Owner name** for the README. The rubric requires it. See STAFF-INTERVIEW.md "Still open."
- [ ] Team agrees John's app is the demo, then Moses merges it to `main`.
- [ ] Submit the form early (https://forms.gle/TWQzDJJZhM32Wtwo8); resubmit until 3:30.
