# Feedback: near-date-app

**For:** John (@clawclawwork-rgb) and his agents · **Checked against:** branch `feat/clawclawwork-rgb` at **90dc24d** (12:06) · **Updated:** Dec 12, ~1:30 PM
**Why these changes:** [`docs/STAFF-INTERVIEW.md`](../STAFF-INTERVIEW.md) (what MCFB staff told us). This file lists tasks only; it doesn't repeat the findings.

## Status
Most of the earlier list is done. Thanks to your Yes/No reply links, the pounds tally and per-browser ticks, this is the demo app. **Four tasks are left.** Last push by **1:45**; Moses merges to `main` at **2:00**.

## Tasks, in order

### 1. Close the public link when you're not recording (2 min)
The Tailscale link you shared (port 8443) resolves to public IP addresses, so **Tailscale Funnel is on and the app is open to anyone who has the link.** The app has no login, so anyone with the link can:
- press Draft, which runs `claude -p` **on your Mac with your Claude account**;
- tap Yes or No links, which changes the replies and the pounds tally in the demo.

Do these:
- [ ] Turn Funnel off now, and back on only while recording. Check with `tailscale funnel status`; turn it off with `tailscale funnel reset`.
- [ ] If the team needs a teammate's phone to open the reply links, use `tailscale serve` (only devices on your tailnet) instead of Funnel.
- [ ] Before recording, delete `local-data/replies.json` so nothing left over from strangers shows.
- [ ] Don't put the ts.net address in the repo. It will show in the reply links on screen during the recording, so turn Funnel off afterward.

### 2. Rank quick-flip partners first (15 min)
- [ ] In `match_partners`, count each partner's non-cancelled calendar distributions from `today` through `today + 6` (`flips`).
- [ ] Sort key: `(full, -flips, not truck, rank, date, -households, pid)`.
- [ ] Reason: "hands out food N times this week, so it can move short-life food fast".
- [ ] Test: two eligible partners on the same date; the one with more distributions this week ranks first.
- [ ] Re-check the demo script's partner picks (P-071 for PID487706, P-033 for PID487623) and update `docs/demo-script.md` to match the screen.

### 3. Label the 60 lb rule as ours (5 min)
MCFB has no per-household number. Keep the rule; just make it honest:
- [ ] On screen: "past our 60 lb per household placeholder (about 50 meals at 1.2 lb each); check with the partner".
- [ ] `nearfood.py:9` comment: "PLACEHOLDER: MCFB has no per-household number (staff, Dec 12)".

### 4. Deli and prepared food first within the same day (5 min)
- [ ] Add `category` to `FILES["pallets"]` in `nearfood.py`.
- [ ] Sort `move` by `(days_left, category != "Deli / prepared", -free_lbs, pallet_id)`.
- [ ] Reason: "ready-made food, about 48 hours: move first".

**Optional, only if 1–4 are done before 1:45:** ask Claude in the offer prompt for a message under about 320 characters before the Yes/No links.

## Rules
- Stay inside `near-date-app/`. Standard library only. Server binds `127.0.0.1`; Funnel or Serve only as described in task 1.
- No names to Claude. Nothing auto-sent. Nothing written into Primarius.
- Every rule has a reason on screen and a test. Run the tests before each push.
- Don't merge into `main`; Moses merges.

## Already done (for the record)
Run steps for Windows · `claude -p` login line · honest README lines · per-browser ticks · demo script (input shot, timing, fallback) · digits-only numbers in drafts · Yes/No reply links, next partner after a No, pounds tally · `local-data/` gitignored.
