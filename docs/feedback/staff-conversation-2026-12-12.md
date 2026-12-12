# Stakeholder Interview Record: Montgomery County Food Bank

| | |
|---|---|
| **Date** | Saturday, December 12, 2026, approximately 12:00 PM |
| **Setting** | Houston Claude Code Impact Lab, University of Houston |
| **Project** | Near-Date Food Allocation (Impact Lab Problem 1) |
| **Participants** | MCFB staff member (primary respondent); project team members |
| **Format** | Informal in-person interview, audio recorded with consent, transcribed with Otter.ai |
| **Duration** | About 16 minutes (the recording ends mid-conversation) |
| **Related documents** | [Findings summary](../STAFF-INTERVIEW.md) · [Implementation feedback](near-date-app.md) · [Team notes index](../README.md) |

---

## Executive Summary

MCFB staff confirmed that ready-made and deli food is a growing, time-critical problem that the current ordering process can't handle: by the time such food is sorted, posted and ordered through the portal, it has often expired. Placement today relies on staff knowing which partner agencies can distribute quickly, and only a small share of the 95 agencies (described as "the 10") have that capacity. Staff stressed that any solution must work with existing systems, keep a complete record of pounds distributed for reporting credit, and support fast, text-based outreach. Fleet routing is being handled by a separate internal effort and is outside our scope.

## Key Findings

| # | Finding | Implication for the project |
|---|---|---|
| 1 | Only a small subset of agencies can "flip" short-life food quickly; agencies with one or two distributions a month cannot. | Rank partners by how often they distribute. Our data shows 12 partners distribute three or more times in the coming week. |
| 2 | Ready-made deli items have about 48 hours of usable life; bread has more tolerance. | Prioritize by food category, not one fixed window. |
| 3 | MCFB has no standard pounds-per-household figure; each agency knows its own demand. MCFB measures food as 1 meal = 1.2 lb. | Don't impose a hard per-household cap. Any threshold must be labeled as ours. |
| 4 | Short-life food sent through the portal often expires before delivery. | A same-day offer process outside the standard order cycle is justified. |
| 5 | Email is the organizational default; text is preferred for speed. | Offers should be short enough to send by text. |
| 6 | MCFB earns poundage credit and must record all food that leaves. | Every offer and acceptance must produce an auditable record. |
| 7 | Retail donations arrive unannounced; contents are known only once unloaded and sorted. | The post-sort inventory export is the right input; the tool should support re-runs during the day. |
| 8 | Route optimization is being built internally. | Routing stays out of scope. |
| 9 | Staff are prototyping a "community ping" for event surplus and asked that solutions integrate with what exists rather than duplicate it. | Position our tool as alongside theirs, not a replacement. |

---

## Transcript by Topic

**About this transcript:** the recording didn't capture who was speaking. Labels are assigned from context:
- **MCFB:** food bank staff.
- **Team:** project team.
- **Unidentified:** the speaker can't be determined.

Wording is lightly edited for readability; filler and repetition are removed. Bracketed notes mark editorial clarifications or passages the transcription garbled. Individuals are identified by role only, and partner agencies are not named.

### 1. Project Introduction (0:00)
**Team:** We're working on the near-date food problem: getting food to partners faster, and reducing the steps between the store, the warehouse and the agency.
**MCFB:** Agreed.

> *Note: the team referred to this as "number three," the problem's number before the organizers renumbered the problems.*

### 2. Intake Timing and Volume (0:47)
**Team:** You mentioned you don't know what you'll receive until that morning, or what's in a pallet and when it expires until it's opened. What's the typical timeline?
**MCFB:** For retail, that's right. It's partly seasonal. We recently increased HEB pickups from two to five days a week and bought 18-wheelers for it. They're filled in the morning, driven to the food bank and offloaded, and the same trucks then deliver partner orders. We move millions of pounds of retail food. On a normal day, a donated pallet is probably broken down and sorted by end of day, though I can't say that's true across the board. The warehouse is extremely busy right now.

**Takeaway:** Sorting usually finishes the same day; volume is high and rising.

### 3. Distribution Quantities (1:44)
**Team:** How many pounds per household is appropriate for one distribution, and when would a partner consider it too much?
**MCFB:** Each partner agency understands its own community: how many clients it serves and what it needs. One partner, for example, distributes Tuesdays, Thursdays and Saturdays to about 250 families and orders its regular inventory to match. We measure food in meals, **one meal being 1.2 pounds**, and we're running separate studies on how much food we should provide per person. That's a separate project. Day to day, each agency knows its own traffic and inventory.

**Takeaway:** There's no MCFB per-household standard; agencies set their own quantities.

### 4. Capacity for Short-Life Food (3:15)
**MCFB:** Ready-made and deli products have to go out the door as fast as possible. **Only certain agencies have the capacity to turn it around quickly.** Agencies with one or two distributions a month aren't in a position to take it. A partner distributing Tuesday, Thursday and Saturday could take a deli sandwich on Thursday and still distribute it Saturday. Increasingly, we're asking agencies whether they'd be willing to accept ready-made products, because of how much we need to move.

**Takeaway:** How often a partner distributes is the main factor in placing short-life food.

### 5. Standard Orders Compared with Short-Life Food (4:00)
**Team:** Can MCFB proactively offer expiring food to agencies? And do agencies pick up, or does MCFB deliver?
**MCFB:** For standard inventory, partners order through the portal, which creates a pick ticket. The warehouse pulls and stages the pallets, and the order ships the next day. Short-life food is different. A deli sandwich that didn't sell will either be thrown away or donated to us. **If we receive it, sort it, post it to the portal and wait for an order, it has already expired.** We're working in hours.
**Team:** Would a three-day window be too long?
**MCFB:** **For some items, yes; for others, no. A ready-made deli sandwich has about 48 hours.**

**Takeaway:** The portal cycle is too slow for ready-made food; the usable window depends on the category.

### 6. Outreach and the "Community Ping" Concept (4:30)
**MCFB:** I've built an early prototype of what I'd call a **community ping**. For example, a venue hosts an event and has 500 sandwiches left over. The question is: who within range right now has the capacity to receive them, and how do they prefer to be contacted? **Email is our default as an organization, but text is much faster.** The model is a flash sale: "Five hundred ready-made sandwiches expiring soon. Can you distribute them tomorrow, or stock them today?" That's what we need.

**Takeaway:** Staff are already prototyping fast outreach; text is the preferred channel for speed.

### 7. Integration and Transparency (6:08)
**Team:** Similar services exist, such as Too Good To Go and MealConnect. Would this supplement them?
**MCFB:** There may well be existing solutions; I'm not familiar with them. **We shouldn't build something that already exists. The question is how to take an existing model and make sure it integrates.** It can't be the warehouse system, the ordering system and a separate text system that don't talk to each other. We earn poundage credit even when food goes directly from a partner store to an agency, but it still has to be recorded. **We have to know the food went out. We need the speed, but we still need the transparency.**

**Takeaway:** Integration and complete record-keeping are requirements, not options.

### 8. Ownership, Drivers and Routing (7:25)
**Team:** Who would run this tool each morning, and could a staff member be named as its owner?
**Unidentified:** Not me.
**MCFB:** It wouldn't be the drivers. A staff member is building an optimized fleet routing tool, and our fleet operator adjusts routes based on truck capacity and orders. Drivers arrive, receive a route and pallets, and go. That's one piece of the puzzle. The other piece is like an old telephone switchboard: **food becomes available, and the question is where to connect it in the community.** That depends on which agencies have capacity. **Not all of them have cold storage, and many rely on volunteers who aren't always available.**

**Takeaway:** No owner was named. Routing is handled internally. Cold storage and volunteer availability limit which partners can take food.

### 9. Segmenting Partner Agencies (9:13)
**MCFB:** **You have to segment our 95 agencies to find the 10 or so that can do this.** Many, such as veterans-only programs, distribute once a month. They do excellent work but can't receive ready-made products. Community centers with walk-in pantries, some open every day, and drive-through models are better suited. We're actively asking more agencies to accept this food.

**Takeaway:** A small group of high-frequency partners should be the main targets.

### 10. Scope and Waste Tracking (10:00)
**Team:** Is same-day ready-made food, like the sandwich example, within this project's scope?
**MCFB:** **Yes. We're receiving more and more of it.**
**Team:** Do you track food that couldn't be saved, and where it goes?
**MCFB:** **Our goal is for all food to have a purpose.** Our produce rescue center sorts donated produce: usable items go to families, the rest to compost. We also send food to pig farmers, protein to wolf sanctuaries, and the rest to compost. Some food is still discarded when it can't be turned around fast enough.
**Unidentified:** In broad terms, the measure of success is keeping the dumpster as empty as possible.

**Takeaway:** Same-day food is in scope. Measuring waste avoided is meaningful to MCFB.

### 11. Frequency of Short-Life Donations (11:40)
**Team:** How often do you receive items that need a very fast turnaround?
**MCFB:** Sometimes daily, especially since we increased HEB pickups. A colleague may have more detail.
**Team:** We had heard it was less frequent.
**MCFB:** It's partly seasonal: holidays and events. For example, a major retailer's annual conference in Houston includes a full store display, and that food is donated to us afterward. We don't know in advance what it will be. It's pushing us to be more responsive. Some food can wait on our dock, but **ready-made food can't sit for days.**

**Takeaway:** Frequency varies; reports conflict. Describe it as "frequent and growing," not "daily."

### 12. Donation Intake Visibility (13:03)
**Team:** Do stores notify MCFB in advance about short-life food?
**MCFB:** A colleague in retail intake would know more, but **to my knowledge we don't know what we're receiving until the truck is opened.** Stores fill large bins (Gaylords) from every department, and we sort them on arrival. We sometimes find **200 deli sandwiches at the bottom of a bin of bread.** We're working with retailers to get advance notice. Our network includes HEB, Target, Costco and a growing number of Dollar General stores.

**Takeaway:** Short-life food is found during sorting; advance notice from retailers is a future input.

### 13. Matching Food to Partner Needs (14:20)
**MCFB:** We receive pet food we didn't request. We direct it to a partner serving senior apartment communities, because they know which residents have pets, and seniors will often feed a pet before themselves. **That's where strategic distribution comes in.**

**Takeaway:** Matching food categories to partner populations adds value and is a future enhancement.

### 14. Transport and Direct Delivery (14:50)
**Team:** Are all trucks refrigerated?
**MCFB:** No.
**Team:** Is short-life food picked up or delivered?
**MCFB:** We collect retail donations with our own trucks: HEB five days a week, Costco two to three. **The goal is for ready-made food to go straight from the retailer to the agency, without going through the food bank and the order process.** Today we deliver it as quickly as we can, relying on **our own knowledge of which agencies have capacity, and calling them.**
**Unidentified:** *[Partially garbled]* A text with a link that a partner can tap to claim the food, first come first served, would be faster than waiting for replies.

*[The recording ends here.]*

**Takeaway:** Direct store-to-agency movement is MCFB's long-term goal. Placement today depends on staff knowledge and phone calls.

---

## Action Items

| # | Action | Owner | Status |
|---|---|---|---|
| 1 | Rank partners by distribution frequency ("quick-flip" partners first) | John | Open |
| 2 | Prioritize deli and prepared food within the same day | John | Open |
| 3 | Present any per-household threshold as a team placeholder, not an MCFB standard | John | Open |
| 4 | Identify a named MCFB staff owner, starting with the retail intake colleague mentioned | Moses | Open |
| 5 | Get permission to quote staff in the demo video | Moses | Open |
| 6 | Describe the tool as working alongside the staff's community ping prototype and the routing effort | Presenter | Open |

## Open Questions for MCFB
1. Who on staff would own this tool day to day?
2. Is "keeping the dumpster as empty as possible" an MCFB measure we may quote?
3. What is the daily cut-off time for adding food to outgoing trucks?
4. Can retailers give advance notice of short-life donations?

---

## Methods and Limitations
- **Source:** a single informal interview, transcribed automatically. The recording doesn't label speakers and ends before the conversation concluded.
- **Speaker labels:** assigned from context and may contain errors. Statements marked "Unidentified" shouldn't be attributed to MCFB.
- **Editing:** wording has been edited for clarity. Passages the transcription garbled are paraphrased and noted in brackets.
- **Representativeness:** the views are one staff member's and may not reflect MCFB policy. Figures mentioned in conversation (store counts, pickup frequency) haven't been independently checked.
- **Privacy:** individuals are identified by role only. No partner agency, client or donor information is included. The original recording and raw transcript aren't stored in this repository.
