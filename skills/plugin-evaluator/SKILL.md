---
name: plugin-evaluator
description: Use when asked to design and run positive, negative and edge-case plugin evaluations.
---

# Design and run positive, negative and edge-case plugin evaluations

Start with --evaluate to exercise the scanner fixtures. For the target, create a clean positive task, an unrelated prompt that must not trigger it, and a missing-permission case. Record input, expected behavior, observable result and pass, fail or untested for each host. Use sanitized fixtures. Do not count scanner tests as live ChatGPT sessions. Repeat the target tasks on desktop and mobile when available.

## Evidence

Use [OpenAI plugin guidelines](https://developers.openai.com/plugins/plugin-guidelines) and the trusted sibling script when relevant. Replace the paths with the installed Skills directory and the staged candidate. Add the options above only when applicable.

```bash
python3 "$SKILLS/chatgpt-codex-plugin-autopilot/scripts/review_plugin.py" "$STAGE"
```

A local result cannot establish directory approval. If execution is unavailable, identify which checks remain untested.
