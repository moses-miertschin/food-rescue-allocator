# Letting stores post same-day food themselves: QR page vs. text bot

**For:** the team (pitch + next steps) and the Retail Sourcing Coordinator · **Updated:** Dec 12, ~2:00 PM
**Parent doc:** [same-day-intake-gap.md](same-day-intake-gap.md) · **Record format:** [intake-extract-schema.md](intake-extract-schema.md)

**Recommendation:** start stores on a **QR-code web page per store**. Build the **text bot** only if the pilot shows stores won't use the page. For today, demo the staff-logged path for real and show both store paths as clearly labeled mock-ups.

## The three ways in

1. **Staff-logged.** A store calls or emails; the coordinator fills a short form in the app. Fields: store (pick from list), category, storage, about how many lbs, ready at, pickup by, use by. Writes one `source = staff` row. Lowest risk; it's what happens today, minus the lost record.
2. **Store QR web page.** A printed QR at the deli / bakery counter opens a page with the store ID already in the link (`/post?s=S-06&k=<per-store code>`). Fields: category (big buttons), about how many lbs (S / M / L or a number), pickup by, use by (defaults by category), optional photo. Writes `source = store_web`, status `posted`.
3. **Store text bot.** The store texts a photo and a line ("2 racks sandwiches, good till tmrw, pick up by 5") to an MCFB number. A bot (Claude vision) reads category, rough amount and dates from the photo and text, asks at most two follow-ups ("Refrigerated? Pickup by what time?"), confirms back, and writes `source = store_sms`, status `posted`.

All three land as `posted`. **A staff member reviews before any partner sees an offer.**

## Comparison

| | Staff-logged | QR web page | Text bot |
|---|---|---|---|
| Effort for the store | A phone call | ~30 s: scan, tap 4 fields, optional photo | Lowest: snap a photo and text, like texting a colleague |
| Effort for MCFB | Coordinator types each one | Review each post (~30 s) | Review each post, plus watch bot mistakes |
| Who is posting (trust) | Staff | Whoever holds the printed code. Code tied to one store; rotate if it leaks | Phone number on an allow-list per store. Numbers change with shift staff |
| Spoofing / abuse | None | Low: unknown code rejected; rate limit per store | Medium: anyone can text the number; spam and abusive texts must be ignored, not answered by the bot |
| Data quality | Good, but second-hand | Good: fixed choices, category defaults for dates | Mixed: photo shows *what*, rarely *how much* or *until when*; the bot must ask |
| Cost | Staff time | Hosting a small page (free tier) | Texting service number + per-message fees + Claude API calls per post; an API key held outside the repo |
| Privacy | IDs only | IDs only; photos of food, not people | Phone numbers become data MCFB must protect; photos may catch people; message text may contain names |
| Fits MealConnect | Yes (staff can also post there) | Overlaps MealConnect's own donor post; keep for stores *not* on MealConnect or for same-day extras | Same overlap; adds a channel MealConnect lacks |
| Ready by 3:30 today | **Yes** (sample CSV, maybe a form) | Mock-up only | Scripted example only |
| Ready Monday | Yes | Static page writing to a sheet/CSV, 2 to 3 pilot stores | No |
| Later | Keep as fallback | Default store path | If page uptake is low |

## Why QR first
- Stores already have a counter and a printer; a QR is one sheet of paper, and the store ID in the link removes the biggest data-entry error.
- Fixed fields give the matcher what it needs (storage, pickup window, use-by), which a photo alone doesn't.
- It's cheap to turn off: change one store's code and the link dies.
- The text bot is the better experience for store staff, but it adds a phone number to run, per-message costs, an always-on Claude call with keys, and abuse handling. Worth it only once stores are posting regularly.

## Guardrails for either store path
- **Known stores only:** per-store code (QR) or allow-listed numbers (text). Everything else is dropped and logged as `rejected`.
- **Nothing goes out automatically:** posts wait for staff review; offers to partners stay drafts a person sends.
- **No names in, no names out:** the page has no name or phone field; the bot strips names and numbers from message text before anything is stored or sent to Claude.
- **Wrong photo:** the bot (or staff on review) can reject "photo doesn't show food" or "doesn't match category"; the store gets a polite "we couldn't use this, please call."
- **Abusive or off-topic texts:** the bot doesn't argue; it replies once with the coordinator's line, marks the number for staff to review, and stops.
- **Food gone before pickup:** the confirmation message asks the store to reply "GONE" (or tap a link) to withdraw; the partner can also mark it. Repeated no-shows show next to the store's future posts.
- **Food safety:** both paths ask "kept cold?" for refrigerated items and remind that temperature-abused food can't be accepted (Texas Good Samaritan protection depends on safe handling).

## What to say in the demo
"Today a staff member logs it. Next, each store gets a QR at the counter: scan, four taps, done. Later, a store could just text a photo and our assistant fills in the rest. Every path ends in the same file, and a person at MCFB approves before any pantry is offered the food."

## Open questions for MCFB (Monday)
1. Which stores already call with same-day surplus, and would they try a QR?
2. Do those stores also post in MealConnect? If so, should our page skip them?
3. Who answers the phone if a partner arrives and the food is gone?
4. Is a text number something MCFB's communications team would allow?
