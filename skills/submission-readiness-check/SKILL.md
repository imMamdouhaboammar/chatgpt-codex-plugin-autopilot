---
name: submission-readiness-check
description: Use when asked to decide which submission requirements remain before upload.
---

# Decide which submission requirements remain before upload

Use the exact staged candidate. Compare the ZIP digest, name, version and retained Skills with the previous release. Run --existing-skills-only only for that listing type. Confirm support and privacy visibility, developer verification and host test evidence. Separate local blockers from review items and portal-only scans. Prepare a handoff with the exact filename and outstanding decisions. Submission and publication require their own authorization.

## Evidence

Use [OpenAI plugin guidelines](https://developers.openai.com/plugins/plugin-guidelines) and the trusted sibling script when relevant. Replace the paths with the installed Skills directory and the staged candidate. Add the options above only when applicable.

```bash
python3 "$SKILLS/chatgpt-codex-plugin-autopilot/scripts/review_plugin.py" "$STAGE"
```

A local result cannot establish directory approval. If execution is unavailable, identify which checks remain untested.
