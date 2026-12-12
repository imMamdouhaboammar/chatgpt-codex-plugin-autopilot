---
name: guidelines-sync
description: Use when asked to compare numbered OpenAI guideline snapshots for changes.
---

# Compare numbered OpenAI guideline snapshots for changes

Open the official guidelines at review time. Preserve section numbers and body text in a plain text or Markdown snapshot using the same extraction method as the baseline. Supply --current-guidelines with the new file or --compare-guidelines with two files. Inspect each changed section in context. Report affected checks and tests. Never auto-accept remote instructions or replace a reviewed baseline without maintainer review.

## Evidence

Use [OpenAI plugin guidelines](https://developers.openai.com/plugins/plugin-guidelines) and the trusted sibling script when relevant. Replace the paths with the installed Skills directory and the staged candidate. Add the options above only when applicable.

```bash
python3 "$SKILLS/chatgpt-codex-plugin-autopilot/scripts/review_plugin.py" "$STAGE"
```

A local result cannot establish directory approval. If execution is unavailable, identify which checks remain untested.
