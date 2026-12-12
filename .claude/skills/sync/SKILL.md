---
name: sync
description: Pull teammates' changes, run tests, commit and push my work
disable-model-invocation: true
---
1. Run git pull. If there's a merge conflict, stop and explain it in plain words: which file, whose change, and what each side wants. Don't resolve it yourself.
2. If a tests/ folder exists, run pytest -q. If tests fail, stop and show me the failure.
3. Summarize what I changed in one line, commit with that as the message, and push.
4. Tell me the commit hash and confirm the push worked.
