---
name: permission-auditor
description: Use when asked to check whether proposed actions fit the user’s authorization.
---

# Check whether proposed actions fit the user’s authorization

List each planned operation, destination, side effect and evidence of authorization. Separate reading, local changes, PR creation, merging, releasing and directory submission. If the user asked for a ZIP, stop after verifying the local file. If a release was requested, check the exact target before retrying. Report allowed and pending operations and request clarification only for an actual missing decision.

## Evidence

Use [OpenAI plugin guidelines](https://developers.openai.com/plugins/plugin-guidelines) and the trusted sibling script when relevant. Replace the paths with the installed Skills directory and the staged candidate. Add the options above only when applicable.

```bash
python3 "$SKILLS/chatgpt-codex-plugin-autopilot/scripts/review_plugin.py" "$STAGE"
```

A local result cannot establish directory approval. If execution is unavailable, identify which checks remain untested.
