# Montgomery County Food Bank — Hackathon Notes
**Date:** December 12, 2026

## Operational observations
- Each pallet is weighed and labeled; the food bank already tracks quantities by food category (e.g., tons of rice).
- No pounds-per-household cap, according to the discussion. The demo appears to impose one; verify and revise this constraint.
- Earlier presentation notes: approximately 70 grocery stores, prepared meals, canned goods, varying shelf lives, and an ATC system for tracking incoming food and its origin. Confirm the system name and available data fields.
- Preferred communication method: text first, then email (confirm with staff).

## Questions for food bank staff
- How much short-shelf-life food currently goes to waste, in pounds or tons per day, month, or year?
- How much incoming food is distributed for human consumption versus rejected, expired, or otherwise diverted? Is this tracked by category, retailer, and reason?
- What happens to expired or rejected food: animal feed, composting, landfill, or another destination? What safety criteria govern each route?
- Can we access historical pallet weights, receipt dates, product identifiers, expiration dates, disposition records, and retailer delivery data to establish a baseline?

## Baseline and impact KPIs
| KPI | Proposed measurement |
|---|---|
| Human food utilization | Pounds distributed for human consumption / pounds received |
| Short-life food waste | Pounds of short-life food discarded per period |
| Disposal rate | Pounds sent to disposal / pounds received |
| Animal-feed diversion | Pounds diverted to animal feed per period |
| Waste reduction | (Baseline waste rate − new waste rate) / baseline waste rate |
| Additional food distributed | Actual human-food distribution minus expected baseline distribution at comparable intake |

Use consistent time periods and food categories, distinguish animal-feed diversion from disposal, and account for inventory carried between periods. No numerical waste baseline has been captured yet.

## Product opportunities
- Start with retailer delivery updates and an incoming-inventory baseline.
- Use SKU/UPC identifiers to identify products and retailer delivery dates to improve inventory visibility; confirm whether available barcode formats include lot or date information.
- Explore camera/OCR-based date-label capture to streamline sorting. Use verified food-bank safety rules and human review; a printed date alone does not establish food safety.
- Prioritize short-life inventory for timely distribution, and track final disposition (human consumption, animal feed, composting, disposal, or other).
- Review the food bank's impact report, agency network, and food-date guidance.

## Existing code and action items
- John reported that the GitHub demo contains documentation, sample data, source code, tests, and a small Python script (reportedly about 25 lines).
- Audit the implementation, allocation logic, assumptions, data quality, edge cases, and test coverage. Code has not yet been audited in this notes chat.
- Verify and remove or make configurable the household weight cap if it conflicts with actual operations.
- Obtain waste and distribution statistics from staff before claiming measurable impact.

## Reference links
- [Montgomery County Food Bank website](https://mcfoodbank.org/) — impact reports and partner-agency information to review.
- [Food Safety / Expiration Date Grace Periods (shared PDF link)](https://share.google/ErBccatsTNJOYKZuY) — verify applicability with staff.
- [Impact Labs December 2026 challenge repository](https://github.com/Houston-Claude-Community/impact-labs-december-2026) — previously shared challenge reference; verify the location of John's demo in the relevant repository.

*Notes reflect the discussion and earlier presentation notes. Operational claims, reference contents, and code have not been independently verified in this compilation.*
