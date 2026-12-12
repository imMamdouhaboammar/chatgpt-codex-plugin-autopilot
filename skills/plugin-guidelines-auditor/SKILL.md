---
name: plugin-guidelines-auditor
description: Use when asked to review a plugin against OpenAI directory guidelines.
---

# Review a plugin against OpenAI directory guidelines

Identify the target surface and components. Record whether Skills, remote services, UI or commerce apply. Run the local review. Map each finding to the linked guideline and inspect context before proposing an edit. For originality, identify the task the native host cannot complete alone. Return applicable sections, evidence, unresolved risks and the next check. Never predict acceptance.

## Evidence

Use [OpenAI plugin guidelines](https://developers.openai.com/plugins/plugin-guidelines) and the trusted sibling script when relevant. Replace the paths with the installed Skills directory and the staged candidate. Add the options above only when applicable.

```bash
python3 "$SKILLS/chatgpt-codex-plugin-autopilot/scripts/review_plugin.py" "$STAGE"
```

A local result cannot establish directory approval. If execution is unavailable, identify which checks remain untested.
