# RescueFlow — Retail Food Rescue & Distribution Optimization

**Event:** Claude Code Impact Lab, University of Houston | December 12, 2026  
**Selected challenge:** Montgomery County Food Bank — Retail pickups  
**Status:** Preliminary concept; subject to the official problem brief and available sample data  
**Development budget:** $100 in Claude API credits (our working ceiling)  
**Submission:** 3:30 PM; approximately 90-second demo video

## 1. Problem statement and motivation

> Food rescued from grocery partners comes in every day, and what arrives changes constantly. Help decide where each day's pickups should go while the food is still fresh.

Choose this challenge because it presents a difficult, interdisciplinary engineering problem, not simply an opportunity to build a chatbot or dashboard. The proposed solution combines food science, thermal/environmental modeling, uncertainty, operations research, logistics, and AI-assisted software development.

The central idea is to estimate the remaining usable quality life of a donated food batch and then use that estimate to recommend where it should be distributed. The goal is to maximize usable food delivered to people, reduce preventable waste, and minimize unnecessary transport while respecting food safety and partner agency constraints.

## 2. Original concept — my approach

- Grocery partners may include large retailers such as Walmart and Target as well as local produce stores. Actual partners, donation types, and pickup practices need confirmation.
- Donations could include potatoes, tomatoes, onions, garlic, cucumbers, spinach, lettuce, and other produce. Ask whether eggs, dairy, meat, poultry, seafood, and frozen products are included, and what refrigeration/freezing infrastructure is available.
- A batch's condition varies according to its age, variety, initial quality, and environmental exposure. A newly delivered batch and an older batch of the same produce should not necessarily receive the same distribution priority.
- Investigate differences between varieties, such as Roma vs. other tomatoes or russet vs. Yukon Gold vs. baby potatoes, where evidence supports meaningful distinctions.
- Research scientific literature on shelf life, food preservation, temperature, humidity, seasonality, and geographic growing/storage conditions. Use evidence relevant to the actual products and environments encountered by the food bank. Montgomery County is north of Houston; local climate may matter, but do not assume all donated food originates in Texas.
- If a retailer receives a batch on December 1 and it has an assumed three-week quality life remaining at receipt, a December 15 donation would have roughly one week left under the same conditions. This is an arithmetic illustration, not a validated shelf-life value for potatoes or any other product.
- Prefer conservative estimates to optimistic estimates. Avoid sending food to a destination that cannot distribute it in time. However, conservative quality estimates do not establish microbial safety.
- Minimize the workload for food bank staff. Ideally, staff enter just the food type/variety and retailer acquisition date, while the application retrieves other information automatically from available records, stored assumptions, weather data, and a research-based food database.
- The application calculates remaining quality life, prioritizes urgent batches, and recommends appropriate destinations. Claude helps build the application; a deterministic numerical engine performs the calculations.
- Before committing to this design, understand the food bank's existing practices: are staff estimating freshness informally, using written standards or established software, or already assessing food quality reliably but struggling to allocate it?

**Research ownership:** I intend to conduct the literature research myself. This document supplies a framework and identifies research questions; no external research, shelf-life values, or scientific coefficients have been added.

## 3. Recommended reframing: two connected engineering problems

1. **Estimate remaining usable quality life:** Given the food type, current condition, age, storage history, and supported research, estimate how much practical distribution time remains, including uncertainty.
2. **Optimize allocation:** Given that time window, decide which eligible partner agencies should receive which quantities, considering transport, demand, storage, distribution schedules, and fairness.

```mermaid
flowchart TD
    A[Donation batch and condition] --> C[Data validation and food safety gates]
    B[Research-backed food profiles and storage history] --> C
    C -->|Eligible| D[Remaining quality-life estimate and uncertainty]
    C -->|Unknown or fails policy| H[Staff review or hold per policy]
    D --> E[Constrained allocation engine]
    F[Agency demand, capacity, hours and turnover] --> E
    G[Transport time and cold-chain capability] --> E
    E --> I[Proposed distribution plan and exceptions]
    I --> J[Staff review and approval]
    K[New donations or disruptions] --> E
```

**Critical scope decision:** If the food bank already provides a usable freshness deadline or approved handling standard, use that as an input rather than replacing it. Prioritize allocation optimization if that is the real bottleneck. If reliable age/storage data are unavailable, implement a policy-based urgency category or supplied quality window rather than an unsupported predictive model.

## 4. Gaps and risks in the original concept

| Gap | Why it matters | Recommended approach |
|---|---|---|
| Retail receipt is not harvest | Food may already have aged in transit or a distribution center. | Use harvest/pack dates where available, or evidence-based remaining-life-at-receipt estimates; distinguish the date types. |
| Weather is not food temperature | Indoor storage, refrigeration, packaging and vehicle conditions can differ drastically from outdoor conditions. | Use actual storage history when available. Use weather only for relevant exposure estimates; explicitly label assumptions. |
| Initial quality and batch variability | Identical produce and dates can yield very different outcomes due to ripeness, bruising, disease, handling and prior exposure. | Include staff condition assessments and uncertainty; do not infer acceptability from dates alone. |
| Freshness vs. safety | Appearance and remaining quality life do not establish whether food is microbiologically safe. | Apply food bank-approved safety gates independently. Missing required evidence or policy failures trigger review/hold, not an AI override. |
| Quantity and demand | Two inputs cannot determine how much food can go to each destination. | Import donation quantities, units, current inventory, and category-specific demand. |
| Agency capability | Agencies differ in cold storage, capacity, operating hours, schedules and acceptance rules. | Maintain an agency profile and enforce eligibility constraints. |
| Distribution and household consumption | A nearby pantry may receive food quickly but distribute it too slowly. | Model time until distribution, existing inventory, and an approved recipient-use buffer. |
| Data granularity | Retailers may not know precise dates or cultivar; mixed loads may be difficult to classify. | Support broad categories, batch/lot identifiers, ranges, and explicit unknowns; require review where necessary. |
| Logistics and cold chain | A mathematically attractive allocation can be physically infeasible. | Check travel times, receiving windows, vehicle capacity and required temperature-control capability. |
| Dynamic uncertainty | Donation quantities, vehicle availability and agency capacity may change during the day. | Replan uncommitted allocations when conditions change; preserve completed or locked assignments. |
| Equity | Optimizing solely for mileage or volume may repeatedly favor larger or closer pantries. | Ask how the food bank defines fair service; incorporate unmet demand and agreed equity rules. |
| Overprecision | A complex formula can look authoritative without sufficient validation. | Show ranges, evidence, assumptions, and a reason for each recommendation; never imply certainty without validation. |
| Integration and adoption | Staff may already use spreadsheets or a legacy system. | Start with the supplied data format, CSV import/export and a simple staff workflow; avoid unnecessary replacement. |

**Important:** Potatoes and other durable produce are not insensitive to temperature or storage conditions. Cold-chain products are not necessarily excluded from retail rescue; verify actual donation categories and approved procedures tomorrow.

## 5. Data requirements and minimal-input design

The design goal is **minimum manual input, not minimum information**. Two fields may be enough to initiate a calculation only if the remaining data are already known, imported, or safely defaulted. They are not sufficient by themselves to guarantee freshness or make a feasible distribution plan.

| Data | Preferred source | Handling if unavailable |
|---|---|---|
| Food category and variety | Donation record or staff | Use supported broader category or review |
| Batch ID, quantity and unit | Donation record | Require before allocation |
| Harvest, packing, receipt, donation dates | Retailer/food bank records | Record date type and uncertainty; never invent dates |
| Current condition and inspection status | Staff/approved intake process | Review or hold according to policy |
| Storage temperature history, packaging, humidity | Retailer records, logs, sensors | Document unknowns; use justified scenario bounds for quality only |
| Current date/time and location | System clock, stored site metadata | Automatic |
| Outdoor weather and exposure | Weather service, actual exposure windows | Optional; do not substitute for food temperature |
| Reference quality life and model coefficients | Reviewed literature/approved food profiles | Unsupported category or conditions flagged |
| Pantry capacity, demand, category acceptance, cold storage | Agency records | Require essential eligibility/capacity data |
| Agency hours, next distribution, turnover and inventory | Agency records or historical data | Conservative verified scheduling assumptions or review |
| Travel time and vehicle availability | Existing routes, maps or supplied matrix | Clearly identified estimates; enforce verified constraints |

Maintain source provenance, timestamps and explicit unknown values. Collect no real personal records during the event; use the provided sample and synthetic data. Keep API keys outside source code and do not transmit unnecessary data to Claude.

## 6. Proposed mathematical approach

### A. Static reference model (baseline)

If the reference quality lifetime `L_ref` is defined from the same starting event as the recorded date and assumes comparable storage conditions:

```text
age = current_time - reference_start_time
R_quality = max(0, L_ref - age)
```

`R_quality` is an estimated quality window, not a safety deadline. Do not use a harvest-based lifetime with a retailer receipt date without accounting for prior age. If the starting reference or required conditions are unknown, do not present an unsupported estimate as a fact.

### B. Environment-dependent degradation (research-dependent)

Potential research framework:

```text
D_now = D_initial + integral[k(food, T(t), RH(t), packaging, ...), dt]
```

- `D` = normalized cumulative quality degradation (dimensionless if normalized to a threshold of 1).
- `k` = degradation rate (1/time under that normalization).
- `T(t)` = actual or explicitly modeled food/storage temperature history.
- `RH(t)` = relative humidity history where relevant and supported.
- `D_initial` = degradation already present at the reference date, where known or estimable.

For a validated cumulative model, the remaining quality life can be estimated as the time until `D` reaches its quality threshold under a specified future storage scenario. A discrete implementation can sum `k_i * delta_t_i` across known exposure segments. Do not assume one degradation law works for all foods; temperature responses can be non-monotonic or exhibit chilling injury, and different failure mechanisms may dominate.

Candidate research topics: postharvest physiology, respiration rates, shelf-life studies, Arrhenius kinetics, Q10 models, zero/first-order kinetics, humidity and packaging effects, cold-chain thermal exposure, and cultivar-specific storage behavior. Use these only when supported by applicable evidence.

### C. Uncertainty and conservatism (stretch)

Where evidence supports ranges or distributions, estimate remaining quality life under favorable, typical, and unfavorable scenarios. Use an agreed conservative planning window rather than a single overly precise prediction. Use quantiles or Monte Carlo simulations only when distributions can be justified; otherwise label results as scenario bounds rather than calibrated probabilities.

Keep approved food safety eligibility independent of this model. An uncertain or favorable quality forecast cannot override safety requirements.

### D. Constrained allocation

Let `x[b,a]` represent the quantity from batch `b` assigned to agency `a` (e.g., pounds). Let `u[b]` be the unallocated quantity.

```text
For each batch b:
    sum_a(x[b,a]) + u[b] = available_quantity[b]
    x[b,a] >= 0, u[b] >= 0

For each agency a and food category c:
    sum_b_in_c(x[b,a]) <= compatible_capacity[a,c]
    sum_b_in_c(x[b,a]) <= remaining_demand[a,c]  # if demand is a hard cap

For each proposed allocation:
    eligible food and agency under approved policies
    compatible storage and transportation capability
    open receiving/distribution window
    transport + wait + distribution + recipient buffer <= planning window
```

Account for shared storage capacity across food categories and existing stock to avoid double-counting. If a batch cannot be split or truck/stop activation matters, use binary variables with the appropriate linking constraints. If no feasible match exists, show the reason and flag for staff action rather than forcing an allocation.

Conceptual optimization objective:

```text
Minimize: w1 * urgency-weighted unallocated food
        + w2 * transportation cost
        + w3 * unmet demand
        + w4 * inequity
        + w5 * disruption to an existing plan (when replanning)
```

Use normalized terms or meaningful cost coefficients. Confirm priorities with the food bank; safety and physical feasibility remain hard constraints regardless of weights. Avoid counting unallocated food as actual waste unless disposition is known.

For a first implementation, use a transportation/allocation model (linear programming if quantities are divisible). Use MILP for indivisible loads or assignment constraints. Full vehicle routing with pickup/delivery time windows is an advanced extension if the sample data and problem scope justify it. Validate the combined allocation and route before presenting a plan as feasible.

## 7. Research plan — to complete independently

Build a compact, versioned evidence table rather than collecting unstructured articles or asking an LLM for shelf-life estimates.

Suggested schema for each food profile:

```text
food_category, variety, quality_endpoint, reference_start_event,
reference_temperature, humidity, packaging, initial_condition,
quality_life_low, quality_life_high, units, model_form, coefficients,
applicable_conditions, source_title, source_url_or_DOI,
publication_year, evidence_limitations, review_status
```

Research priorities:

1. Identify the donated categories and the food bank's approved intake/safety rules first.
2. Find evidence for remaining quality life and the conditions under which it was measured.
3. Identify what dates the source uses as the starting point: harvest, pack, purchase, receipt, etc.
4. Investigate temperature and humidity dependence, handling, initial quality, cultivar and packaging where relevant.
5. Record model applicability, uncertainty and limitations. Distinguish quality endpoints from food safety standards.
6. Compare conflicting evidence, use conservative supported bounds, and seek operational validation before real-world use.

Start with a few common categories actually represented in the sample data. Expand the database later instead of trying to model every produce variety during the event. This plan deliberately includes no fabricated research findings or coefficients.

## 8. Claude Code Impact Lab implementation strategy

### Recommended architecture

- **Python** for local calculation and simulation.
- **Pandas** for CSV ingestion, transformation and tabular output.
- **SciPy `linprog` / `milp` or OR-Tools** for constrained allocation; OR-Tools routing if the actual brief requires routing. Choose one primary solver initially.
- **Streamlit** for a lightweight staff dashboard; CSV or SQLite for local persistence if necessary.
- **Claude API (optional at runtime)** for structured extraction from donation notes and clear explanations of solver outputs; validate extracted fields before use. Never let an LLM invent shelf lives, safety rules, capacities or optimization results.
- **Git and tests** for version control, reproducibility, and validation.

These are proposed tools, not organizer requirements. Adjust based on team skills, laptop compatibility, installed dependencies and the official dataset. Keep the core solution functional without a live Claude API, maps or weather connection; external services may cost money or fail.

### Build in layers — ambitious target, reliable fallback

| Priority | Deliverable | Definition of done |
|---|---|---|
| P0 | Understand actual problem and sample data | Confirm objective, required constraints, data definitions and staff workflow. |
| P1 | Working data-to-allocation pipeline | Import sample donations and agencies, validate, use approved urgency/quality inputs, solve allocation, display exceptions. |
| P2 | Quality-life module | Implement supported reference windows or research-backed model with explicit assumptions and uncertainty. |
| P3 | Dynamic replanning | Simulate a late donation or capacity/cold-storage disruption; recalculate while preserving committed work. |
| P4 | Routing and scenario analysis | Add time-window/vehicle constraints and compare alternatives if data supports them. |
| P5 | Predictive modeling | Historical forecasting or calibrated probabilistic degradation, only with adequate evidence and time. |

Target P1–P3, with P4 as a stretch. P5 is a longer-term research direction, not a promise for a one-day event. If the food bank already supplies quality deadlines, P2 becomes an input-validation layer and time can shift toward routing/replanning.

### Suggested repository structure

```text
rescueflow/
  README.md
  CLAUDE.md                 # concise requirements, assumptions, budget and tests
  data/                     # synthetic / provided sample data only
  food_profiles/            # research-backed and versioned evidence
  src/
    ingest.py
    safety.py               # approved policy checks; not a safety prediction model
    quality.py
    allocation.py
    replan.py
  tests/
  app.py
  requirements.txt
  demo/
```

### $100 Claude API budget

| Phase | Spending ceiling |
|---|---:|
| Requirements and architecture | $10 |
| Data validation, quality and allocation engine | $25 |
| Replanning and routing | $20 |
| Dashboard and integration | $10 |
| Testing and debugging | $15 |
| Reserve | $20 |
| **Total** | **$100** |

- Treat these as caps, not expected expenditure; use the model options/prices actually available at the event. Monitor aggregate API spend, not only a single session.
- Use one focused task per Claude Code session, a concise `CLAUDE.md`, small code changes, targeted file reads, and deterministic tests. Avoid repeated full-repository reviews and excessive parallel agents.
- Run calculations, optimization, validation and simulations locally. They consume no Claude API tokens. Runtime AI calls should be bounded, optional, and separately monitored.
- Set a checkpoint at $80 spent; preserve the remaining $20 for critical fixes and a working demo. If necessary, drop stretch features rather than exhaust the budget.
- Do not assume additional teammates' credits are available. The organizer email states $100 per participant, but our plan uses $100 as the total working ceiling.

## 9. Validation and demonstration

Compare the proposed engine with the food bank's current method if it is provided. Otherwise, clearly label a first-come-first-served or nearest-eligible-agency baseline as synthetic; optionally compare a greedy priority heuristic as well.

Metrics: eligible pounds allocated; urgent pounds allocated; unallocated pounds and reasons; estimated transport time/distance; unmet demand; equity using the agreed definition; feasibility violations (target zero); solve/replan time; and changes to previously committed allocations. Measure actual waste reduction only if outcome data exists.

Test scenarios:

- New and older batches of the same produce category have different supported quality windows.
- A nearby agency cannot distribute an urgent batch before its planning deadline, but a farther eligible agency can.
- A donation exceeds one agency's capacity; split it only when permitted.
- Cold storage becomes unavailable; remove infeasible assignments and replan.
- A late donation arrives; allocate without undoing completed deliveries.
- Missing dates, unknown food category, incompatible storage, closed agencies, no feasible destination and inconsistent quantities produce explicit exceptions, not invented values.
- A safety gate fails even though the estimated quality window is favorable; prevent allocation pending approved disposition.
- If modeling quality, validate against independent observations or approved reference examples when available. Synthetic tests prove implementation behavior, not scientific or food safety accuracy.

**90-second demo concept:** Show today's incoming batches, their supported urgency/quality windows, the optimized destination recommendations and reasons, then introduce a disruption and show the revised plan. End with a measured comparison against the baseline and disclose what is synthetic or unvalidated. Do not claim real-world impact based solely on a simulation.

## 10. Questions to ask the food bank tomorrow

### Highest priority — determine actual scope

1. What does the current retail pickup and allocation workflow look like, from store pickup to distribution? Is food delivered directly to agencies or routed through the food bank?
2. Where is the main bottleneck: determining food condition, matching food to agency needs, vehicle routing, communicating changes, or something else?
3. What does "while the food is still fresh" mean operationally? Do you already assign a quality window or urgency category? What policies/standards govern acceptance, safety, and disposition?
4. What fields exist for each donation? Harvest/pack/retail receipt dates, labels, donation timestamps, category/variety, quantity, and condition assessments?
5. Which sample datasets will we receive, what do they represent, and what is the required output? What would a successful recommendation look like to a dispatcher?

### Food categories and quality

- Which retailers and products are involved? Do donations include eggs, dairy, meat, poultry, seafood, prepared foods and frozen items, or mainly produce and shelf-stable products?
- How is condition inspected? Can staff identify batch-level ripeness or damage? Do retailers share storage or temperature records?
- Is there a cold chain? Are vehicles refrigerated, and which receiving partners can safely handle each category?
- Are products sourced locally or through national distribution networks? Do acquisition dates and varieties actually exist at a useful level of detail?
- Are spoilage/disposition outcomes recorded, and can they validate a quality-life model?

### Allocation and logistics

- What determines eligibility, demand, capacity, receiving hours and distribution schedules for each partner? How current is that data?
- How quickly do agencies distribute each type of food? Should we account for the time families need to use it?
- Can loads be split across multiple agencies? Are there minimum shipment sizes or fixed pickup routes?
- What happens when actual donations differ from expected amounts, a pantry refuses a load, or vehicle availability changes?
- What fairness or service-level rules are required? Are there priority populations or geographic constraints?
- What systems or spreadsheet formats must the solution work with? Is a staff-approved recommendation enough, or is a dispatch-ready route expected?
- How do you measure success now, and which trade-offs would you prefer: food utilized, speed, mileage, equity, or staff time?

## 11. Execution plan for the event

- Tonight: read the problem, prepare questions, verify Claude Code (`claude --version`), create/verify the Claude Console account and locate the Organization ID. The organizers say the full brief and sample data will be released at kickoff so everyone starts together; keep preparation to learning and conceptual planning rather than a prebuilt submission unless the rules permit it.
- 8:30–9:00 AM: check-in and networking. 9:00 AM: official kickoff. Confirm any event rules on prior work and team formation.
- After the brief: inspect sample data and agree on the real objective, safety boundaries, and a minimum demonstrable product. Timebox this step.
- Late morning: implement and test P1; use a simple baseline and ensure the solver produces feasible recommendations.
- Early afternoon: add evidence-supported quality modeling and dynamic replanning; add routing only if essential or time permits.
- By approximately 2:30 PM: freeze major features; validate and prepare the demo. Submit before 3:30 PM. Finalist live demonstrations begin at 4:00 PM.

Times other than the confirmed organizer milestones are proposed planning checkpoints, not the official agenda.

## 12. Final design principles

- Pursue the hardest useful problem, not complexity for its own sake.
- Research first; equations second; code third. Do not fabricate evidence to fill a data gap.
- Use AI for interpretation, development and communication; use mathematics and approved rules for calculations and constraints.
- Distinguish quality prediction from food safety decisions, and place staff in control.
- Build a reliable baseline before adding advanced features. A transparent, validated allocation engine is preferable to an impressive-looking but unsupported shelf-life predictor.
- Optimize for the food bank's actual workflow. The final design must respond to the official brief, not assumptions in this document.

**Working research question:** How can we estimate the remaining usable quality life of donated food under varying environmental and storage conditions, and use that information to optimize distribution across a food bank's partner network under real operational constraints?
