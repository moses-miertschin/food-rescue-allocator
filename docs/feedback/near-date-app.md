# Feedback: near-date-app

**For:** John (@clawclawwork-rgb) and his agents · **Checked against:** GitHub branch `feat/clawclawwork-rgb` at **90dc24d** (12:06) **and your live app, version 12/12 12:55 PM** (read-only: only `/`, `/api/list`, `/list.csv` and `/sheet` were loaded; no drafts, no reply links) · **Updated:** Dec 12, ~1:40 PM
**Why these changes:** [`docs/STAFF-INTERVIEW.md`](../STAFF-INTERVIEW.md) (what MCFB staff told us). This file lists tasks only; it doesn't repeat the findings.

## Status
This is the demo app. **The new "Same Day Saver" tab is the staff's "flash sale" idea**, built: prepared food goes out by text to every partner who can take it today, and the tab shows who claimed it. Strong demo material. **Five tasks are left, starting with pushing your code.** Last push by **1:45**; Moses merges to `main` at **2:00**.

## Tasks, in order

### 0. Push what's running (2 min) — blocks the merge and the submission
- [ ] Your live app (12:55, with Same Day Saver and Restart Demo) is **not on GitHub**; the branch stops at 12:06. Push it to `feat/clawclawwork-rgb` now. The judges only see what's in the repo.

### 1. Close the public link when you're not recording (2 min)
The Tailscale link you shared (port 8443) resolves to public IP addresses, and **at ~1:35 it loaded from outside your network with no login.** So Funnel is on and the app is open to anyone who has the link. The app has no login, so anyone with the link can:
- press Draft, which runs `claude -p` **on your Mac with your Claude account**;
- tap Yes or No links, which changes the replies and the pounds tally in the demo.

Do these:
- [ ] Turn Funnel off now, and back on only while recording. Check with `tailscale funnel status`; turn it off with `tailscale funnel reset`.
- [ ] If the team needs a teammate's phone to open the reply links, use `tailscale serve` (only devices on your tailnet) instead of Funnel.
- [ ] Before recording, delete `local-data/replies.json` so nothing left over from strangers shows.
- [ ] Don't put the ts.net address in the repo. It will show in the reply links on screen during the recording, so turn Funnel off afterward.

### 2. Rank quick-flip partners first (15 min)
Live check: no reason mentions how often a partner distributes, so this isn't in yet. Today one partner (P-067) is the top pick for 4 of the first 8 pallets.
- [ ] In `match_partners`, count each partner's non-cancelled calendar distributions from `today` through `today + 6` (`flips`).
- [ ] Sort key: `(full, -flips, not truck, rank, date, -households, pid)`.
- [ ] Reason: "hands out food N times this week, so it can move short-life food fast".
- [ ] Test: two eligible partners on the same date; the one with more distributions this week ranks first.
- [ ] Re-check the demo script's partner picks (P-071 for PID487706, P-033 for PID487623) and update `docs/demo-script.md` to match the screen.

### 3. Label the 60 lb rule as ours (5 min)
MCFB has no per-household number. Live check: the version log calls 60 a placeholder, but the partner reasons never mention it, so staff can't see why a partner dropped. Keep the rule; just make it visible and honest:
- [ ] On screen: "past our 60 lb per household placeholder (about 50 meals at 1.2 lb each); check with the partner".
- [ ] `nearfood.py:9` comment: "PLACEHOLDER: MCFB has no per-household number (staff, Dec 12)".

### 4. Same Day Saver: make sure it stays inside the rules (10 min)
- [ ] Confirm "Send", "Text" and "Email" only **open a draft in the staff member's own text or email app** and never send by themselves. Say so on the tab ("Nothing is sent until you press send in your own app").
- [ ] "Check all" is on by default, so every eligible partner is included. Say on screen that staff choose who gets it.
- [ ] Add a test for which partners Same Day Saver includes (storage fits, hands out food today).
- [ ] Add one line about it to the README ("What it does") and `docs/demo-script.md`.

### 5. Optional: deli first in the Morning list (5 min)
Same Day Saver now covers ready-made food, so this is optional. In the Morning list, deli comes first today only because it has the most pounds.
- [ ] Sort `move` by `(days_left, category != "Deli / prepared", -free_lbs, pallet_id)`, and add `category` to `FILES["pallets"]`.

## Rules
- Stay inside `near-date-app/`. Standard library only. Server binds `127.0.0.1`; Funnel or Serve only as described in task 1.
- No names to Claude. Nothing auto-sent. Nothing written into Primarius.
- Every rule has a reason on screen and a test. Run the tests before each push.
- Don't merge into `main`; Moses merges.

## Already done (for the record)
Run steps for Windows · `claude -p` login line · honest README lines · per-browser ticks · demo script (input shot, timing, fallback) · digits-only numbers in drafts · Yes/No reply links, next partner after a No, pounds tally · `local-data/` gitignored · text-style offers (Same Day Saver) · Restart Demo button · version log.
