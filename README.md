# ChatGPT/Codex Plugin Autopilot

[![CI](https://github.com/imMamdouhaboammar/chatgpt-codex-plugin-autopilot/actions/workflows/ci.yml/badge.svg)](https://github.com/imMamdouhaboammar/chatgpt-codex-plugin-autopilot/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/imMamdouhaboammar/chatgpt-codex-plugin-autopilot?label=release&color=4F6FFF)](https://github.com/imMamdouhaboammar/chatgpt-codex-plugin-autopilot/releases/latest)

Turn an agentic repository into a ChatGPT or Codex plugin. Find workflows in playbooks, prompts and scripts, decide which ones to share, and build a ZIP you can verify before distribution.

**[Install on ChatGPT](https://chatgpt.com/plugins/plugins_6aa18553c9cc8191b84488f479859228)** · [GitHub release 2.2.0](https://github.com/imMamdouhaboammar/chatgpt-codex-plugin-autopilot/releases/tag/v2.2.0) · [18 Skills](#skills) · [Optional local MCP](#optional-local-mcp-for-codex)

GitHub and the ChatGPT directory have separate release schedules. Check the version shown on the directory page before installing.

## What changed in 2.2.0

Eight review Skills cover user authorization, privacy, listing language and release evidence. The offline scanner reports likely problems with a rule, guideline section, location and suggested fix. These are project checks. Review findings in context and test the candidate on both ChatGPT desktop and mobile.

```bash
tools=skills/chatgpt-codex-plugin-autopilot/scripts
python3 "$tools/review_plugin.py" /path/to/staged-plugin --evaluate --existing-skills-only
python3 "$tools/review_plugin.py" /path/to/staged-plugin --compare-guidelines before.txt after.txt
```

Use the existing-listing flag only when updating a Skills-only plugin. Exit 1 indicates a local block. Exit 0 still requires manual review. The evaluation exercises scanner fixtures, not a live model. Supply numbered text snapshots from the [guidelines](https://developers.openai.com/plugins/plugin-guidelines) or use `--current-guidelines current.txt` against the bundled section hashes. Formatting differences may require review. No background requests are made.

## Choose a download

| Goal | Release asset | Manifest |
|---|---|---|
| Update the existing OpenAI Skills listing or use Codex compatibility metadata | [Standard ZIP](https://github.com/imMamdouhaboammar/chatgpt-codex-plugin-autopilot/releases/download/v2.2.0/chatgpt-codex-plugin-autopilot-2.2.0.zip) | `.codex-plugin/plugin.json` |
| Share the Skills with an Agent Plugins 1.0.0 host | [Portable ZIP](https://github.com/imMamdouhaboammar/chatgpt-codex-plugin-autopilot/releases/download/v2.2.0/chatgpt-codex-plugin-autopilot-2.2.0-portable.zip) | `plugin.json` |

Both ZIPs share the package name `chatgpt-codex-plugin-autopilot`. Choose one per installation. The GitHub source archive includes development files and is unsuitable for plugin upload.

**For maintainers updating the OpenAI listing**, select the existing plugin in the [developer dashboard](https://platform.openai.com/plugins/manage), choose **Upload plugin** and upload the complete standard ZIP unchanged. Keep the Skills-only configuration. Review the detected version, 18 Skills and listing fields before submission. [OpenAI update instructions](https://developers.openai.com/plugins/deploy/submission)

## Install in Codex

Use the source checkout for local development, the optional server and the commands below.

```bash
git clone --branch v2.2.0 https://github.com/imMamdouhaboammar/chatgpt-codex-plugin-autopilot.git
cd chatgpt-codex-plugin-autopilot
codex plugin marketplace add "$PWD"
codex plugin add chatgpt-codex-plugin-autopilot@plugin-autopilot
```

To link individual Skills into supported local clients, review `install.sh` and run `bash install.sh`. For a repository-owned copy, run `bash init.sh` in a working copy and follow its checks.

## Try a workflow

> Inspect this repository and rank the workflows that could become public Skills. Show me what should stay private before changing files.

> Check this staged plugin for public submission. Tell me which MCP settings require a live test and which I can fix offline.

> Compare these two ZIPs. List removed Skills and changed files, then explain whether the upgrade changes the plugin identity or runtime.

## Skills

| Skill | Purpose |
|---|---|
| `chatgpt-codex-plugin-autopilot` | Coordinate conversion, validation, packaging and submission |
| `plugin-runtime-auditor` | Check package format, MCP authentication and host compatibility |
| `agentic-repo-discovery` | Find candidate agentic workflows and set the public/private boundary |
| `workflow-to-skill-compiler` | Convert playbooks, commands, and prompts into portable Skills |
| `plugin-experience-architect` | Define public Skill set, architecture, and discovery behavior |
| `host-workspace-operator` | Native read/list/search/grep/write/patch/shell/Python operations |
| `sandbox-python-executor` | Require real Python execution evidence when available |
| `plugin-brand-identity-designer` | Create product-specific SVG identity (light + dark + icon) |
| `plugin-directory-listing-writer` | Prepare accurate Plugin Directory fields and reviewer metadata |
| `submission-pack-builder` | Assemble submission evidence without confusing local proof with approval |
| `plugin-guidelines-auditor` | Review a plugin against OpenAI directory guidelines |
| `skill-behavior-auditor` | Inspect Skill instructions for unsafe tool routing or conflicting directives |
| `privacy-reviewer` | Trace data flow and minimize exposure before packaging |
| `permission-auditor` | Check whether proposed actions fit the user’s authorization |
| `metadata-quality-reviewer` | Review listing language, claims, category and starter prompts |
| `plugin-evaluator` | Design and run positive, negative and edge-case plugin evaluations |
| `submission-readiness-check` | Decide which submission requirements remain before upload |
| `guidelines-sync` | Compare numbered OpenAI guideline snapshots for changes |

## Analyze and validate a project

Use Python 3.10+ and run these commands from the checkout. Set `source` to the repository and `stage` to a clean directory containing only the intended package files.

```bash
tools=skills/chatgpt-codex-plugin-autopilot/scripts
source=/path/to/repository
stage=/path/to/staged-plugin
python3 "$tools/analyze_repo.py" "$source" --json
python3 "$tools/plugin_doctor.py" "$stage" --target public --json
python3 "$tools/validate_plugin.py" "$stage" --json
python3 "$tools/package_plugin.py" "$stage" /tmp/candidate.zip --json
python3 "$tools/verify_archive.py" /tmp/candidate.zip --json
```

Keep ZIP output outside the staged directory. For an existing Skills-only listing, add `--existing-skills-only` to the doctor command. Use `--target local` to inspect desktop configurations. Portable builds support versioned Skills packages with descriptions. The doctor can inspect portable runtime settings, but the builder refuses to discard a required runtime.

## Build and verify Plugin Autopilot

```bash
python3 -m unittest discover -s tests -v
python3 scripts/self_check.py
python3 skills/chatgpt-codex-plugin-autopilot/scripts/build_directory_pack.py . --listing submission/listing.json --json
python3 scripts/build_release.py --out-dir dist
python3 scripts/build_release.py --out-dir dist --format portable
(cd dist && shasum -a 256 -c SHA256SUMS && shasum -a 256 -c SHA256SUMS-portable)
```

Each checksum file covers its matching ZIP and JSON inventory. To compare an upgrade against a trusted baseline, run the verifier from a trusted checkout.

```bash
python3 skills/chatgpt-codex-plugin-autopilot/scripts/verify_archive.py \
  dist/chatgpt-codex-plugin-autopilot-2.2.0.zip \
  --baseline previous.zip --fail-on-breaking --json
```

A removed Skill or a change in package name, architecture or format fails the compatibility check. File changes still require review. Add `--sha256 "$TRUSTED_SHA256"` to check an independently supplied digest.

## Optional local MCP for Codex

Use the source checkout and Python 3.10+ for this adapter. Set the workspace to a narrow directory containing just the repositories and ZIPs to review. The server runs over stdio, makes no remote calls, and returns results to the connected client. It has no write, shell or publishing tools. Keep the source checkout available after registration.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r scripts/requirements-mcp.txt
codex mcp add plugin-autopilot -- "$PWD/.venv/bin/python" "$PWD/scripts/autopilot_mcp.py" --root "/absolute/path/to/review-workspace"
codex mcp get plugin-autopilot
# To disconnect later: codex mcp remove plugin-autopilot
```

| Tool | Example arguments | Result |
|---|---|---|
| `review_plugin` | `{"path":"stage"}` | Offline policy findings and manual review items |
| `discover_repo` | `{"path":"source"}` | Workflow counts and up to 25 ranked candidates |
| `validate_plugin` | `{"path":"stage"}` | Package defects and Skill inventory |
| `check_runtime` | `{"path":"stage","target":"public","existing_skills_only":true}` | Transport, hooks and authentication findings |
| `verify_zip` | `{"path":"candidate.zip"}` | ZIP integrity, optionally pinned with `sha256` |
| `compare_zips` | `{"baseline":"old.zip","candidate":"new.zip"}` | File changes and compatibility findings |

For example, ask Codex to compare two releases, identify removed Skills, then check the staged directory for public submission blockers. Use `compatible` for the comparison decision. A successful comparison can report incompatibilities.

The ZIPs do not register this server. For offline diagnostics without MCP use `python3 skills/chatgpt-codex-plugin-autopilot/scripts/plugin_doctor.py /path/to/stage --target public --json`. The doctor checks runtime declarations only. Run package validation separately. See [OpenAI packaging](https://developers.openai.com/plugins/build/plugins), [submission](https://developers.openai.com/plugins/deploy/submission) and [Codex MCP](https://developers.openai.com/codex/mcp).

## GitHub Action

This example checks a staged plugin in the `plugin/` directory and writes its archive to a sibling directory.

```yaml
name: Check plugin
on: [push, pull_request]
permissions:
  contents: read
jobs:
  package:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803
      - uses: imMamdouhaboammar/chatgpt-codex-plugin-autopilot@v2.2.0
        with:
          path: plugin
          action: review
      - uses: imMamdouhaboammar/chatgpt-codex-plugin-autopilot@v2.2.0
        id: plugin
        with:
          path: plugin
          action: package
          output-dir: dist
      - uses: actions/upload-artifact@043fb46d1a93c77aae656e7c1c64a875d1fc6a0a
        with:
          name: verified-plugin
          path: ${{ steps.plugin.outputs.plugin-path }}
```

Choose `analyze`, `review`, `validate`, `package` or `build-directory-pack` for an explicit task. The default `auto` packages a recognized plugin and analyzes other repositories. Directory listing generation uses the Codex manifest. For an opt-in scaffold PR, use `action: analyze` with `create-pr: true` in a trusted workflow with contents and pull request write permissions. See [all inputs and outputs](https://github.com/imMamdouhaboammar/chatgpt-codex-plugin-autopilot/blob/v2.2.0/action.yml).

## Project

Maintained by [Mamdouh Aboammar](https://github.com/imMamdouhaboammar) · [MIT license](LICENSE) · [Support](SUPPORT.md) · [Security](SECURITY.md) · [Privacy](PRIVACY.md) · [Terms](TERMS.md)
