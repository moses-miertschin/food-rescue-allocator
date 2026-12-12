# Feedback: near-date-app (branch `feat/clawclawwork-rgb`, commit f114846)

From: Moses (problem owner), Dec 12, ~11:45. Reviewed by reading the code only: the tests and the app were not run on Moses's machine.

## Verdict
This is the strongest piece in the repo and the **proposed demo app**. It already does the ranked morning list, past-date flags, the oldest-first trap, truck-coming ranking, staff picks a partner, Claude drafts with a number check, the warehouse printout, and CSV download. Our `run.py` skeleton on `main` covers less. Finish this app; don't build a second one.

The team still has to confirm this choice. Until then, change only files inside `near-date-app/`.

## Rules for agents working on this
- Stay inside `near-date-app/`. Don't edit files at the repo root (`allocate.py`, `rules.py`, `load.py`, `run.py`, `CLAUDE.md`); other people own them.
- Keep it Python standard library only. No new packages.
- Keep the server on `127.0.0.1`. Never bind `0.0.0.0` and never add a tunnel.
- Don't change what goes to Claude: pallet IDs, items, counts, days left, partner ID and type only. No names.
- Nothing sends messages and nothing writes into Primarius. Staff approve everything.
- Every new rule gets a plain-English reason shown to staff, and a test.
- Commit small and push to `feat/clawclawwork-rgb` after each task works. Run the tests before each push.

## Security check (done, passed)
- No API keys, tokens or secrets in the branch. No outbound network code except running `claude -p`.
- Server binds `127.0.0.1:8703` (`src/app.py:238`). Good: local only.
- `src/app.py:37` runs `claude -p` on **whoever runs the app, with their Claude login**. Fine for the demo; say so in the README "How to try it" so nobody is surprised.

## Tasks, in priority order

### 1. Fix the run instructions (5 min) — blocks everyone else from trying it
- [ ] `README.md:23` says `cd 03-retail-pickups`. The folder is `near-date-app`. Fix it.
- [ ] Teammates are on Windows, where the command is `python`, not `python3`. Show both: `python3` (Mac/Linux) / `python` (Windows), in the run, test and help lines (`README.md:23`, `:27`).
- [ ] Add one line: drafts use `claude -p` with the Claude login of whoever runs the app; without it, the template is used.
- **Done when:** a teammate on Windows can follow the README from a fresh clone and see the page.

> **12:55 — John, your commit 4851d82 added `LBS_PER_HOUSEHOLD_CAP = 60` as a hard rule (`nearfood.py:9`, `:161`). That followed the earlier version of this file; staff have since told us MCFB has no per-household number. Turn it into the warning-only rule in 2b below: keep the ranking change if you like, but say in the reason that it's our placeholder, and don't present it as an MCFB rule.** Your one-tap Yes/No reply links are great. They're the "flash sale" claim flow staff described, so make them a demo moment.

### 2. Apply what MCFB staff told us (45 min) — see `docs/STAFF-INTERVIEW.md` on `main`
Updated ~12:15 after talking to food bank staff. **There's no pounds-per-household number to cap with** (each agency knows its own traffic), so don't add the 60 lb cap from the earlier version of this file. Do these instead:

**2a. Rank "quick-flip" partners first.** This is the staff's own words and their own mental model: "only certain agencies have the capacity to flip it quick"; "who are the 10" of 95. In the sample data, 12 partners distribute 3+ times in the next 7 days, 19 twice and 51 once.
- [ ] In `match_partners`, count each partner's non-cancelled distributions from `today` to `today + 6` days in the calendar (`flips`).
- [ ] Add `-flips` to the sort key right after `full`: `(full, -flips, not truck, rank, date, -households, pid)`.
- [ ] Reason line: "hands out food 3 times this week, so it can move short-life food fast".
- [ ] Test: two eligible partners, same date; the one with more distributions this week ranks first.

**2b. Show meals per household instead of capping pounds.** MCFB counts 1 meal = 1.2 lb.
- [ ] In the reason, add "about N meals per expected household", where N = pounds already offered to that partner (including this pallet) ÷ 1.2 ÷ `expected_households`.
- [ ] If N is above 10, add a warning for staff: "large for this distribution, check with the partner". **10 is our placeholder, not an MCFB number.** Label it in the code and the README. Warn only; don't block.

**2c. Ready-made food goes first.** Asked whether 3 days is the right cutoff, staff said "for some items, yes; for some items, no. For a ready-made deli sandwich, I have 48 hours." Bread has more wiggle room.
- [ ] Add `category` to the pallet columns read in `nearfood.py` (`FILES["pallets"]`). It exists in `p1_inventory_on_hand.csv`.
- [ ] In `morning_list`, sort `move` by `(days_left, category != "Deli / prepared", -free_lbs, pallet_id)`, so deli and prepared food comes first within the same day.
- [ ] Reason line for those pallets: "ready-made food: about 48 hours, move first".

**2d. Drafts read like a text.** Staff: "email is our default, but text is rapid fire," and they framed fast offers "like a flash sale." The "claim link, first to claim" idea is ours, not a staff requirement.
- [ ] Tell Claude in `OFFER_PROMPT` to keep the message under about 320 characters, plain words, ending "Reply YES + pallet IDs. First yes gets it." Keep the call script as is.

- **Done when:** the top suggestion for each pallet is a quick-flip partner where one is eligible, deli is at the top of the list, and the tests pass.

### 3. Honest README lines (5 min) — required by the submission form
- [ ] "Today" is fixed at 12/11/2026 (`src/app.py:27`) and must change for a new export.
- [ ] The store pickup log is not used.
- [ ] The 10-meals-per-household warning is our placeholder; MCFB has no fixed number (each agency knows its own traffic).
- [ ] Add one line under "Who it's for" or "How it works": "Rules shaped by MCFB staff at the event: quick-flip partners first, ready-made food first, text-style offers."
- [ ] Fill in the team name and members, or leave them for Moses, but don't leave `[team name]`.

### 4. Demo safety (10 min)
- [ ] All users share one set of ticks, and "Start over" clears everyone's (review.md risk 1). For the recording, run the app on one machine only and press Start over first. Note this in `docs/demo-script.md`.
- [ ] Add a 3-second shot of the input CSV at the start of the demo script, since the judges want to see what went in (review.md next step 4).
- [ ] Time one full draft with Claude on the event Wi-Fi. If it takes more than 15 s, demo with drafts made beforehand, or show the template fallback and say so.

### 5. Only if 1–4 are done
- [ ] The number check only catches digits; "thirty-six cases" passes (review.md risk 4). Either add the common number words or tell Claude in the prompt to write all quantities as digits.
- [ ] A per-partner same-day reply deadline in the drafts ("reply YES by 2 PM"). Alex's research (`docs/research/near-date-corollary-industries.md`, idea 3) supports it.

## Not to do today
- Don't rewrite the app in pandas or Streamlit to match the root `CLAUDE.md` stack. It works; leave it.
- Don't add routing, distances, maps or a partner login. There's no location data, and the brief doesn't ask for them.
- Don't merge into `main` yourself. Moses will merge once the team agrees.

## Open questions for food bank staff (Moses is asking; don't guess)
Answered ~noon (see `docs/STAFF-INTERVIEW.md`): no fixed pounds per household; ready-made food is about 48 hours, so 3 days is too long for it; text preferred for speed.
Still open:
- Name of the staff member who will own this. It goes in the README.
- Cut-off time to make today's truck.
