# food-rescue-allocator
Claude Code Impact Lab, Dec 12 — Problem 1: Near-date food (Montgomery County Food Bank). Called "Problem #3: Retail Pickups" before the organizers renumbered the problems on Dec 10.

## ▶ Demo video (90 seconds)
**[Watch on YouTube: https://youtu.be/qmBZSAY_XPs](https://youtu.be/qmBZSAY_XPs)**

Team **All Food Savers**. The app in the video is in [near-date-app/](near-date-app/). Sample data only; partner replies are simulated and nothing is sent.

**Team: start with [docs/README.md](docs/README.md)**. It lists every note in reading order and says which are current. The staff interview is in [docs/STAFF-INTERVIEW.md](docs/STAFF-INTERVIEW.md).

Problem Statement: Food rescued from grocery partners comes in every day, and what arrives changes constantly. Help decide where each day's pickups should go while the food is still fresh.

## Who owns this

> ### ⚠️ TODO: name a food bank staff member who owns this tool.
> The judging rubric counts a tool as done **only** when a named staff member owns it. Ask the food bank staff in the room who would run this every morning.
>
> **Owner:** _TODO (name)_, Retail Sourcing Coordinator, Montgomery County Food Bank

## What this is
A morning tool for short-life food. It reads the warehouse's pallet export, finds the pallets with only days left, and suggests which partner agencies can hand each one out in time, with a one-sentence reason for each. Pallets nobody can take, or that are past their date, are flagged for staff. A staff member approves every match. Nothing is sent automatically, and nothing is written into Primarius.

## Who it's for
The Retail Sourcing Coordinator, who today places bread, produce and deli food from memory of which partners can move it fast. The warehouse lead gets a printout, since warehouse staff don't have Claude.

## What it hands back
Everything lands in [`deliverable/`](deliverable/): an approved-offers spreadsheet, a flagged list, message drafts staff send, and a printable sheet for the warehouse. Nothing lives only in the app.

## How to run it from a fresh clone
Needs Python 3.10+ and git.
```
git clone https://github.com/moses-miertschin/food-rescue-allocator.git
cd food-rescue-allocator
pip install -r requirements.txt
streamlit run app.py
```
Then open http://localhost:8501. (`app.py` is being built today.)

Optional: copy `CLAUDE.local.md.example` to `CLAUDE.local.md` for your personal notes to Claude. It's gitignored.

## Branches: work on yours, merge to main every hour
Each person has a branch: `feat/moses-miertschin`, `feat/abhi-patel-mece`, `feat/alexreeves17`, `feat/cheshirecat8`.

Start of the day:
```
git fetch
git switch feat/<your-handle>
```
Every hour, on the hour, while it still runs:
```
git switch main
git pull                          # get everyone else's merges
git merge feat/<your-handle>      # bring in your work
pytest -q                         # if tests exist: must pass before pushing
git push                          # main is updated for everyone
git switch feat/<your-handle>
git merge main                    # start the next hour from the team's latest
```
- **Conflict?** Stop, and talk to the person whose change it is. Don't pick a side alone.
- **Merge only what runs.** If your work is half-done, skip the merge this hour.
- Force pushes and `git reset --hard` are blocked for Claude in `.claude/settings.json`.
- Last merge to main: **2:00 PM** (feature freeze). Record the demo from `main`.

## Data
Invented sample data only; see [data/README.md](data/README.md). No real records, no API keys, anywhere in the repo or its history.
