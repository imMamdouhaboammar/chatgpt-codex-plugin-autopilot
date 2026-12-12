---
name: metadata-quality-reviewer
description: Use when asked to review listing language, claims, category and starter prompts.
---

# Review listing language, claims, category and starter prompts

Compare display name, subtitle, category and developer with the current listing. Map every claim to a bundled capability. Distinguish optional tools from installed features. Check support and privacy links, avoid promotions and implied endorsements, and propose three outcome-focused prompts with distinct intents. Preserve the existing package identifier when updating.

## Evidence

Use [OpenAI plugin guidelines](https://developers.openai.com/plugins/plugin-guidelines) and the trusted sibling script when relevant. Replace the paths with the installed Skills directory and the staged candidate. Add the options above only when applicable.

```bash
python3 "$SKILLS/chatgpt-codex-plugin-autopilot/scripts/review_plugin.py" "$STAGE"
```

A local result cannot establish directory approval. If execution is unavailable, identify which checks remain untested.
