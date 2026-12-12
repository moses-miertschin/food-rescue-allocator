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

### 2. Add a pounds-per-household cap (30 min) — the most visible logic gap
Today a partner is limited only by pallet slots (`nearfood.py:155`, `full = load.get(pid, 0) >= room`). On `main`, the same rule gave one partner 2,039 lb for a distribution expecting 6 households (340 lb per household). A food bank judge will spot that.
- [ ] Add a constant in `nearfood.py` next to `HORIZON`: `LBS_PER_HOUSEHOLD_CAP = 60  # PLACEHOLDER: not a food bank number; Moses is asking MCFB staff`.
- [ ] In `morning_list`, track the free pounds already given to each partner as top pick, alongside `load`.
- [ ] In `match_partners`, treat a partner as full when (pounds already given + this pallet's `free_lbs`) > `LBS_PER_HOUSEHOLD_CAP` × that distribution's `expected_households`, the same way the slot rule works: it drops below partners with room, it isn't removed.
- [ ] Add a reason line when it applies, for example: "already offered about 1,200 lb for about 15 households today".
- [ ] Test: two pallets, one partner with few households and one with many; the second pallet goes to the bigger distribution.
- **Done when:** no top pick exceeds the cap on the sample data. Show the before and after for P-039.

### 3. Honest README lines (5 min) — required by the submission form
- [ ] "Today" is fixed at 12/11/2026 (`src/app.py:27`) and must change for a new export.
- [ ] The store pickup log is not used.
- [ ] The pound cap value is a placeholder until the food bank gives a number.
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
- Pounds per household that's sensible for one distribution (replaces the placeholder in task 2).
- Is a 3-day window and a 2-day hand-out limit (`HORIZON`, `HANDOUT_DAYS` in `nearfood.py:7-8`) right?
- Cut-off time to make today's truck. Email or text for offers?
- Name of the staff member who will own this. It goes in the README.
