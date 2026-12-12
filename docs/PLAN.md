# RescueFlow — plan for Dec 12
Merges Moses's plan and Abhi's RescueFlow brief. The official brief and sample data at kickoff override everything here.

## The decision
For each rescued lot: which partner agency can get it to people before it stops being usable? The closest agency is not always the best one.

## Success metric
Primary: pounds placed with an agency that distributes before the lot's planning window ends.
Also: zero cold-chain violations; unplaced pounds, each with a reason; need-weighted fairness; comparison against a nearest-agency baseline.

## Scope
P1 (working end to end by 12:00): load sample data → assign every lot or mark it unplaced → one-sentence reason per assignment → Streamlit table.
P2 (by 2:00): surprise donation → re-run → plan changes while committed assignments stay put. Side-by-side with the nearest-agency baseline.
Stretch (only if P1 and P2 are done): swap the greedy engine for scipy linprog behind the same allocate() contract.
Out of scope today: degradation/temperature models, weather data, vehicle routing, live AI calls at runtime. Abhi's brief covers these as future work.

## Engine v1: greedy
Sort lots by hours left, soonest first. For each lot, pick among eligible agencies (cold storage if needed, next distribution before the lot's window ends, capacity left) by best need-to-distance score. No eligible agency → unplaced, with the reason.

## Food rules (Moses owns rules.py). Planning windows, not safety rules.
| Category | Window after pickup | Needs cold | Freezable | Best fit |
|---|---|---|---|---|
| Prepared/deli | same day | yes | sometimes | soup kitchen, shelter |
| Dairy | 1–3 days | yes | no (milk) | pantry with cooler, distributing soon |
| Meat | 1–2 days fresh | yes | yes, freeze right away | agency with freezer |
| Bread/bakery | 1–2 days | no | yes | any; extra goes in the freezer |
| Produce (soft) | 1–3 days | some | no | soup kitchen, distributing today |
| Produce (hardy) | 5–10 days | no | no | any pantry |
| Shelf-stable | weeks or longer | no | n/a | warehouse or any agency |
If the sample data includes the food bank's own deadlines or urgency categories, use those instead.

## Ask the food bank in the first 30 minutes
1. Does food go store → agency directly, or through the warehouse?
2. What's the biggest bottleneck: judging freshness, matching food to agencies, or trucks and drivers?
3. Do you already assign a use-by window or urgency category?
4. Which agencies have coolers or freezers, and when do they distribute?
5. What would a good recommendation look like to a dispatcher?

## Timeline
9:00 kickoff · 10:00 data + roles · 12:00 P1 end to end · 1:30 surprise donation · 2:00 feature freeze · 3:15 demo recorded · 3:30 submit · 4:00 finalist demos

## Cut order at 2:00
Map → linprog stretch → editable inputs → baseline comparison. Never cut: assignments with reasons, the unplaced list, the surprise-donation re-run.

## 90-second demo
0–10s the problem in one sentence · 10–25s today's messy pickups · 25–55s allocate and narrate two decisions · 55–75s surprise donation, re-run · 75–90s the number vs the baseline, and what's synthetic
