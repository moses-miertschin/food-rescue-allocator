# Feedback: near-date-app — scorecard vs your latest code

For: John (@clawclawwork-rgb) and his agents. Checked against branch `feat/clawclawwork-rgb` at commit **90dc24d** (12:06), by reading the code; it hasn't been run on Moses's machine yet.
Updated: Dec 12, ~1:05 PM. Background: `docs/STAFF-INTERVIEW.md` (what MCFB staff told us at noon) on `main`.

## Bottom line
Great work. **Most of the first list is done**, and you added things we didn't ask for that are now the best part of the demo (one-tap Yes/No reply links, the pounds tally, next partner after a No). **Three things are left, about 30 minutes**, all from the staff interview. Then freeze at 2:00.

## ✅ Done (no action)
| Task | Where |
|---|---|
| README run steps: right folder, `python` on Windows, `claude -p` login line | README.md:21-31 |
| Honest lines: fixed "today", store pickup log unused, cap is a placeholder | README.md:45-47 |
| Shared ticks fixed: each browser keeps its own | README.md:29 |
| Demo script: 3-second input shot, single machine, Claude timed (~5 s), fallback rehearsal | docs/demo-script.md |
| Number check: prompt tells Claude to use digits ("36, not thirty-six") | src/app.py:206 |
| Claim flow: Yes/No links, next partner after a No, pounds tally | README.md:40 |
| Replies saved in `local-data/` are gitignored | near-date-app/.gitignore |
| Server still local-only (`127.0.0.1`) | src/app.py:389 |

## ⬜ Left to do, in order (~30 min)

### 1. Rank "quick-flip" partners first (15 min) — the most important change
Staff said only "certain agencies have the capacity to flip it quick" ("who are the 10" of 95); partners with one or two distributions a month "aren't in the game." In the sample data, 12 partners distribute 3+ times in the next 7 days.
- [ ] In `match_partners`, count each partner's non-cancelled calendar distributions from `today` through `today + 6` (`flips`).
- [ ] Sort key: put `-flips` right after `full`, so it becomes `(full, -flips, not truck, rank, date, -households, pid)`.
- [ ] Reason line: "hands out food N times this week, so it can move short-life food fast".
- [ ] Test: two eligible partners on the same date; the one with more distributions this week ranks first.
- [ ] **Re-check the demo script's partner picks** (P-071 for PID487706, P-033 for PID487623). The top suggestions may change; update `docs/demo-script.md` to match the screen.

### 2. Make the 60 lb rule a labeled placeholder in the reasons (5 min)
Staff: MCFB has **no** per-household number ("each partner agency kind of understands its own neighbor"); they count 1 meal = 1.2 lb. Your README already says 60 is a placeholder, which is honest. Keep the rule, but:
- [ ] Wherever the cap shows up on screen, say it's ours: for example "past our 60 lb per household placeholder (about 50 meals); check with the partner".
- [ ] Update the comment at `nearfood.py:9`: "PLACEHOLDER: MCFB has no per-household number (staff, Dec 12)". Drop "Moses is asking."

### 3. Deli and prepared food first within the same day (5 min)
Staff: "For a ready-made deli sandwich, I have 48 hours." Bread has more wiggle room.
- [ ] Add `category` to `FILES["pallets"]` in `nearfood.py` (the column exists in the export).
- [ ] In `morning_list`, sort `move` by `(days_left, category != "Deli / prepared", -free_lbs, pallet_id)`.
- [ ] Reason line for those pallets: "ready-made food, about 48 hours: move first".

### 4. Optional, only if 1–3 are done before 1:45: offers read like a text
Staff: "Email is our default… but text is rapid fire."
- [ ] In the offer prompt, ask for a message under about 320 characters before the Yes/No links. Keep the call script as is.

## For the demo script (Abhi or whoever records can do this; not John)
Add one or two **staff lines** (only the ✅ ones in `docs/STAFF-INTERVIEW.md`, credited to "food bank staff"):
- Problem: "For a ready-made deli sandwich, I have 48 hours."
- The list: "Only certain agencies have the capacity to flip it quick."
- Close: "We need that speed, but we still need the transparency." (Point at the pounds tally and the CSV.)

## Rules (unchanged)
- Stay inside `near-date-app/`. Standard library only. Server on `127.0.0.1`.
- **Don't set `BASE_URL` to a public address or a tunnel today.** The reply links stay on the demo computer.
- No names to Claude, nothing auto-sent, nothing written into Primarius.
- Every rule gets a reason on screen and a test. Run the tests before each push.
- Don't merge into `main` yourself; Moses merges.

## Freeze
- **1:45:** last feature push to your branch.
- **2:00:** Moses merges to `main`; fixes only after that.
