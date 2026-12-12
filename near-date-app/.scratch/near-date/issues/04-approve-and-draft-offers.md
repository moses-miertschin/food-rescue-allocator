# 04: Approve and draft offer messages with Claude

**What to build:** Staff tick one partner per pallet and press "Draft offers". The page shows one draft per partner (call script for "call first"), written by Claude from the facts, with reply-YES instructions, room warnings, and a template fallback with a note when Claude is down or adds numbers.

**Blocked by:** 03

**Status:** done

- [x] Drafts grouped per partner
- [x] Claude reply with a number not in the facts falls back to the template
- [x] Claude missing or timing out falls back to the template with a plain note
- [x] One real `claude -p` call verified from the running app
