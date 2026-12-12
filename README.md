# ChatGPT/Codex Plugin Autopilot

[![CI](https://github.com/imMamdouhaboammar/chatgpt-codex-plugin-autopilot/actions/workflows/ci.yml/badge.svg)](https://github.com/imMamdouhaboammar/chatgpt-codex-plugin-autopilot/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/imMamdouhaboammar/chatgpt-codex-plugin-autopilot?label=release&color=4F6FFF)](https://github.com/imMamdouhaboammar/chatgpt-codex-plugin-autopilot/releases/latest)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](./LICENSE)
[![Marketplace](https://img.shields.io/badge/GitHub%20Marketplace-Plugin%20Autopilot-blue?logo=github)](https://github.com/marketplace/actions/chatgpt-codex-plugin-autopilot)
[![Skills: 10](https://img.shields.io/badge/skills-10-blueviolet)](./skills/)
[![Tests](https://img.shields.io/badge/tests-unittest-blue)](./tests/)
[![Author: Mamdouh Aboammar](https://img.shields.io/badge/author-Mamdouh%20Aboammar-orange)](https://github.com/imMamdouhaboammar)

> **Self-hosting Plugin autopilot** — convert agentic repositories into focused, validated, deterministically packaged ChatGPT/Codex Plugins.
>
> © 2026 **Mamdouh Aboammar** — MIT License

---

There are excellent agentic workflows sitting inside repositories that most people will never use.

Sometimes they live in `AGENTS.md`. Sometimes they are buried in playbooks, prompts, custom agents, scripts, commands, or repo-specific conventions. They may work brilliantly for the original author and still be awkward to discover, install, or reuse in ChatGPT and Codex.

Plugin Autopilot is built for that gap.

Give it an agentic repository. It finds the workflows worth sharing, helps decide what should become public Skills, keeps internal material out of the package, chooses whether an external MCP/app boundary is genuinely required, adds a common host-workspace Skill for file/repository work, prepares the visual identity and Plugin Directory listing, executes local verification when the host allows it, validates the package, and builds deterministic release artifacts.

And Plugin Autopilot is itself a Plugin. It packages and validates the same Skills it uses to convert other repositories.

## Install

```bash
# Clone and run the universal installer (links skills into all detected AI harnesses)
git clone https://github.com/imMamdouhaboammar/chatgpt-codex-plugin-autopilot.git
bash chatgpt-codex-plugin-autopilot/install.sh

# Or via npm/Bun
bun add -g chatgpt-codex-plugin-autopilot
# npx chatgpt-codex-plugin-autopilot
```

Supported AI harnesses: **Claude Code**, **Gemini CLI / Antigravity**, **Codex**, **Cursor**.

## Codex and Agent Plugins

From a trusted source checkout, install through a local Codex marketplace:

```bash
codex plugin marketplace add "$PWD"
codex plugin add chatgpt-codex-plugin-autopilot@plugin-autopilot
```

Choose one build per installation. Both expose the same ten Skills and share an identifier.

| Audience | Build command | Manifest |
|---|---|---|
| Codex compatibility and existing listing | `python3 scripts/build_release.py` | `.codex-plugin/plugin.json` |
| Agent Plugins 1.0.0 Skills hosts | `python3 scripts/build_release.py --format portable` | `plugin.json` |

Each creates its own ZIP, inventory and checksum file in `dist/`. Run `(cd dist && sha256sum -c SHA256SUMS && sha256sum -c SHA256SUMS-portable)` after building both. Portable validation targets versioned Skills packages with descriptions. Runtime-backed portable packages can be inspected, but this builder refuses to strip their runtime. Directory listing generation uses the Codex source manifest.

### Optional local MCP for Codex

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
| `discover_repo` | `{"path":"source"}` | Workflow counts and up to 25 ranked candidates |
| `validate_plugin` | `{"path":"stage"}` | Package defects and Skill inventory |
| `check_runtime` | `{"path":"stage","target":"public","existing_skills_only":true}` | Transport, hooks and authentication findings |
| `verify_zip` | `{"path":"candidate.zip"}` | ZIP integrity, optionally pinned with `sha256` |
| `compare_zips` | `{"baseline":"old.zip","candidate":"new.zip"}` | File changes and compatibility findings |

For example, ask Codex to compare two releases, identify removed Skills, then check the staged directory for public submission blockers. Use `compatible` for the comparison decision. A successful comparison can report incompatibilities.

The ZIPs do not register this server. For offline diagnostics without MCP use `python3 skills/chatgpt-codex-plugin-autopilot/scripts/plugin_doctor.py /path/to/stage --target public --json`. The doctor checks runtime declarations only. Run package validation separately. See [OpenAI packaging](https://developers.openai.com/plugins/build/plugins), [submission](https://developers.openai.com/plugins/deploy/submission) and [Codex MCP](https://developers.openai.com/codex/mcp).

## Quick start

```bash
# Analyze a repository for plugin conversion
python3 skills/chatgpt-codex-plugin-autopilot/scripts/analyze_repo.py /path/to/repo --json

# Validate an existing plugin package
python3 skills/chatgpt-codex-plugin-autopilot/scripts/validate_plugin.py . --json

# Build a verified release ZIP
python3 scripts/build_release.py --out-dir dist

# Run the full test suite
python3 -m unittest discover -s tests -v
```

## Verify an upgrade with 2.0

Use the verifier from a trusted checkout. Both packages are inspected offline in temporary directories. No scripts from the input ZIPs run.

```bash
verify=skills/chatgpt-codex-plugin-autopilot/scripts/verify_archive.py
python3 "$verify" candidate.zip --sha256 "$TRUSTED_SHA256" --json
python3 "$verify" candidate.zip --baseline previous.zip --fail-on-breaking --json
```

The JSON inventory includes SHA256, size and executable status per file. Comparison lists added, removed and modified files, plus Skill additions and removals. Invalid packages and checksum mismatches return exit code 1. With `--fail-on-breaking`, a removed Skill, changed plugin name or changed architecture also returns 1. Review behavioral changes separately. A digest only establishes integrity against the supplied value, so obtain it independently.

Existing commands still work. To upgrade the GitHub Action, pin `imMamdouhaboammar/chatgpt-codex-plugin-autopilot@v2.0.0`. Release builds also produce `inventory.json` alongside the ZIP and checksums.

## GitHub Action (Marketplace)

Integrate Plugin Autopilot directly into any agentic repository or CI/CD workflow with zero setup.

```yaml
# .github/workflows/plugin.yml
name: ChatGPT & Codex Plugin Autopilot

on:
  push:
    branches: [main]
    tags: ['v*']
  pull_request:
  workflow_dispatch:

jobs:
  autopilot:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Run Plugin Autopilot
        uses: imMamdouhaboammar/chatgpt-codex-plugin-autopilot@v2.0.0
        with:
          path: '.'
          action: 'auto' # 'auto' | 'analyze' | 'validate' | 'package' | 'build-directory-pack'
          output-dir: 'dist'
          fail-on-error: 'true'
          summary: 'true'

      - name: Attach Plugin Release Artifact
        if: startsWith(github.ref, 'refs/tags/v')
        uses: softprops/action-gh-release@v2
        with:
          files: |
            dist/*.zip
            dist/SHA256SUMS
```

### Action Modes

| Mode | Purpose | Description |
| :--- | :--- | :--- |
| `auto` *(default)* | Adaptive Execution | Detects if `.codex-plugin/plugin.json` exists; validates and packages if present, otherwise analyzes repository workflows. |
| `analyze` | Repo Discovery | Scans `AGENTS.md`, Skills, playbooks, and commands to produce actionable plugin architecture recommendations. |
| `validate` | Preflight Linting | Runs full security and contract verification (manifests, semver, SVG luminance, archive safety). |
| `package` | Deterministic Release | Compiles a clean, byte-for-byte deterministic ZIP archive with computed SHA-256 checksums. |
| `build-directory-pack` | Submission Assets | Prepares listing metadata, icons, and reviewer packets for ChatGPT/Codex Plugin Directory submission. |

### Inputs & Outputs

- **Inputs:**
  - `path`: Target repository or plugin directory (default: `.`)
  - `action`: Mode to execute: `auto` | `analyze` | `validate` | `package` | `build-directory-pack` (default: `auto`)
  - `create-pr`: Automatically scaffold plugin files and open a Pull Request when running in analyze mode (default: `false`)
  - `pr-title`: Title for the scaffold Pull Request (default: `🤖 [Plugin Autopilot] Scaffold ChatGPT/Codex plugin structure`)
  - `pr-branch`: Custom branch name for the PR (default: auto-generated `plugin-autopilot/scaffold-<timestamp>`)
  - `output-dir`: Directory for packaged release archives (default: `dist`)
  - `fail-on-error`: Halt workflow step on validation errors (default: `true`)
  - `summary`: Output rich markdown summary to GitHub Step Summary (default: `true`)

- **Outputs:**
  - `ok`: `true` if operation completed successfully without errors
  - `architecture`: Detected architecture (`skills-only` | `mcp-backed` | `hybrid`)
  - `skills-count`: Number of discovered or validated skills
  - `plugin-path`: Path to built release ZIP archive
  - `sha256`: SHA-256 digest of release package
  - `pr-url`: Web URL of opened Pull Request (when `create-pr: true`)
  - `pr-number`: Issue/PR number of opened Pull Request

### 🤖 Auto-Scaffold Pull Requests (`create-pr: true`)

When integrated into any repository with agentic skills, prompts, or workflows, Plugin Autopilot can automatically inspect your codebase and open a Pull Request ready for review:

```yaml
# .github/workflows/autopilot-scaffold.yml
name: Scaffold ChatGPT / Codex Plugin

on:
  workflow_dispatch:

permissions:
  contents: write
  pull-requests: write

jobs:
  scaffold:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Autopilot Scaffold PR
        uses: imMamdouhaboammar/chatgpt-codex-plugin-autopilot@v2.0.0
        with:
          create-pr: true
```

The auto-generated PR will include:
1. `.codex-plugin/plugin.json`: Plugin manifest derived from repository discovery.
2. `assets/`: Valid SVG brand logos (`logo-light.svg`, `logo-dark.svg`, `mark.svg`).
3. `submission/listing.json`: Directory listing packet for ChatGPT / Codex submission.
4. `skills/`: Reusable agent skills compiled from discovered workflow candidates.
5. `.github/workflows/codex-plugin.yml`: Automated CI/CD pipeline to validate and package future plugin releases.

## The 0.6 flow

```text
AGENTIC REPO
    |
    v
DISCOVER
Skills, agents, playbooks, prompts, commands, runtime signals
    |
    v
DECIDE
preserve | compile | reference | runtime | internal | discard
    |
    v
COMPILE
Turn real workflows into focused portable Skills
    |
    v
WORKSPACE
Add host-native read/list/search/grep/write/patch/shell/Python behavior
    |
    v
EXECUTE
Use host Python and repository tools when available, with real evidence
    |
    v
DESIGN
Shape the Plugin around user jobs
    |
    v
BRAND
Create product-specific light + dark SVG identity
    |
    v
LIST
Prepare public Plugin Directory metadata and reviewer material
    |
    v
PROVE
Tests -> preflight -> deterministic package -> clean extraction
```

The goal is not to copy every folder from a repository into a Plugin. The goal is to preserve the useful agentic behavior and make it portable without pretending the Plugin has permissions or tools the current host did not provide.

## Start with repository discovery

```bash
python3 skills/chatgpt-codex-plugin-autopilot/scripts/analyze_repo.py /path/to/repo --json
```

The analyzer is dependency-free and read-only. It reports:

- existing Skills
- agent definitions such as `AGENTS.md`
- workflow/playbook/command/prompt candidates
- MCP/app/hook signals
- `skills-only`, `MCP-backed`, or `hybrid` architecture recommendation
- a `hostWorkspace` capability profile
- conversion next actions
- warnings such as undeclared `.mcp.json` or `.app.json`

For repository conversions, the analyzer recommends a common workspace baseline with:

```text
read
list
search
grep
write
patch
shell
python
```

These are host-native capabilities. Plugin Autopilot does not invent Plugin manifest permissions for them.

## Add workspace behavior to the generated Plugin

For a file or repository-oriented Plugin:

```bash
python3 skills/chatgpt-codex-plugin-autopilot/scripts/install_host_workspace_skill.py /path/to/plugin
```

This installs `skills/host-workspace-operator/` into the target Plugin.

The installer is deliberately conservative:

- if the Skill is missing, it installs the canonical copy
- if the installed copy is identical, it does nothing
- if the target contains a customized copy, it refuses to overwrite it

The generated Skill follows a simple operating rule:

- read/list/search/grep before mutation
- patch before broad replacement when possible
- write only when the workflow is authorized to change files
- shell only when repository commands are actually needed
- Python for deterministic parsing, transformations, hashes, packaging, and verification
- never claim a tool ran when the host did not provide it

## Host Python in ChatGPT and Codex

`skills/sandbox-python-executor/` adds an execution policy for local deterministic work.

OpenAI refers to Code Interpreter as the **python tool**. When ChatGPT provides that tool and verification matters, the Skill tells the model to actually use it instead of returning a code block and calling the work tested.

Typical uses:

- parse manifests and reports
- inspect archives
- calculate SHA256
- run Plugin Autopilot's dependency-free Python validators/packagers
- transform mounted files
- verify deterministic calculations

When Python is unavailable, the Skill requires the model to say so and keep execution-dependent conclusions unverified.

This does not add a remote code-execution service or fake `code_interpreter` field to the Plugin manifest.

## Included Skills

### `chatgpt-codex-plugin-autopilot`

The main orchestrator for conversion, validation, packaging, submission preparation, and release discipline.

### `agentic-repo-discovery`

Finds candidate agentic workflows and sets the public/private boundary.

### `workflow-to-skill-compiler`

Converts real playbooks, commands, prompt chains, and agent workflows into portable Skills while preserving decisions, approvals, tests, evidence, and stop conditions.

### `plugin-experience-architect`

Defines the public Skill set, architecture, starter prompts, host-workspace capability profile, mutation boundary, and discovery behavior.

### `host-workspace-operator`

A shared policy for native read/list/search/grep/write/patch/shell/Python operations supplied by the host.

### `sandbox-python-executor`

Requires real Python execution evidence when the host exposes Python and deterministic execution matters.

### `plugin-brand-identity-designer`

Creates a product-specific square SVG identity with light and dark variants plus a compact icon.

### `plugin-directory-listing-writer`

Prepares accurate Plugin Directory fields, starter prompts, capability language, public URLs, and reviewer-facing metadata.

### `submission-pack-builder`

Assembles evidence for the exact validated artifact without confusing local readiness with OpenAI approval.

## Host tools are not Plugin permissions

OpenAI surfaces and models can expose different tool sets. Modern models may support capabilities such as file search, Code Interpreter, hosted shell, apply patch, computer use, MCP, and tool search, but availability depends on the product/model/session.

Plugin Autopilot therefore uses capability-oriented Skills rather than undocumented manifest fields.

For example, a generated Skill can say:

```text
search for the relevant implementation
read the matching files
patch the smallest required change
run the relevant tests
```

The current host decides which actual tools satisfy those operations.

For an external authenticated service, use a documented MCP/app boundary. For local workspace behavior, use the host-native capability profile.

## Architecture choices

Autopilot supports:

- **Skills-only** for portable workflows that need no external service
- **MCP-backed** when the core job depends on external authenticated data/actions
- **Hybrid** when reusable process lives in Skills while remote operations live behind MCP/apps

Local read/write/search/grep/shell/Python behavior alone does not make a Plugin MCP-backed.

Plugin Autopilot itself remains Skills-only.

## Brand pack

Autopilot-prepared public Plugins should include:

```text
assets/
  logo-light.svg
  logo-dark.svg
  <composer-icon>.svg
```

The light and dark variants share one geometry and should represent the real job of the Plugin.

## Directory listing pack

Build it with:

```bash
python3 skills/chatgpt-codex-plugin-autopilot/scripts/build_directory_pack.py . --listing submission/listing.json --json
```

The repository-maintained pack covers Name, Subtitle, Description, Category, Developer name, Website, Customer support, Privacy policy, Terms, Version, Package name, Capabilities, starter prompts, and brand asset paths.

Publisher identity still has to match the verified OpenAI identity used during submission. Repository metadata cannot prove that by itself.

## Strict preflight

When execution is available, actually run:

```bash
python3 skills/chatgpt-codex-plugin-autopilot/scripts/validate_plugin.py . --json
python3 skills/chatgpt-codex-plugin-autopilot/scripts/build_directory_pack.py . --listing submission/listing.json --json
python3 skills/chatgpt-codex-plugin-autopilot/scripts/package_plugin.py . /tmp/plugin-a.zip --json
python3 skills/chatgpt-codex-plugin-autopilot/scripts/package_plugin.py . /tmp/plugin-b.zip --json
cmp /tmp/plugin-a.zip /tmp/plugin-b.zip
unzip -Z1 /tmp/plugin-a.zip
```

Then extract the archive into a clean directory and validate the extraction again.

## Self-hosting contract

This repository uses its own Plugin scripts and Skills to check its own release surface.

A release is blocked unless:

1. unit/regression tests pass
2. the directory listing pack passes
3. the staged Plugin self-validates
4. the package contains all expected Skills, including workspace and Python execution policies
5. deterministic archive builds match
6. archive contents are inspected
7. a fresh extraction validates again

Local verification:

```bash
python3 -m unittest discover -s tests -v
python3 skills/chatgpt-codex-plugin-autopilot/scripts/build_directory_pack.py . --listing submission/listing.json --json
python3 scripts/self_check.py
python3 scripts/build_release.py --out-dir dist
```

The release scripts do not claim OpenAI Plugin Directory approval.

## Current distribution context

The Plugin Directory is the public discovery surface across ChatGPT and Codex. Plugins can package Skills and, when required, app/MCP integrations. Skills remain the portable workflow unit.

The current OpenAI contract can change. Plugin Autopilot therefore requires re-checking official OpenAI documentation before public submission or when changing tool/dependency declarations.

## Skills included (10)

| Skill | Purpose |
|---|---|
| `chatgpt-codex-plugin-autopilot` | Main orchestrator — conversion, validation, packaging, submission |
| `plugin-runtime-auditor` | Check package format, MCP authentication and host compatibility |
| `agentic-repo-discovery` | Find candidate agentic workflows and set the public/private boundary |
| `workflow-to-skill-compiler` | Convert playbooks, commands, and prompts into portable Skills |
| `plugin-experience-architect` | Define public Skill set, architecture, and discovery behavior |
| `host-workspace-operator` | Native read/list/search/grep/write/patch/shell/Python operations |
| `sandbox-python-executor` | Require real Python execution evidence when available |
| `plugin-brand-identity-designer` | Create product-specific SVG identity (light + dark + icon) |
| `plugin-directory-listing-writer` | Prepare accurate Plugin Directory fields and reviewer metadata |
| `submission-pack-builder` | Assemble submission evidence without confusing local proof with approval |

## Architecture

```mermaid
flowchart TD
    A["Agentic Repository"] --> B["Discover\nSkills · Agents · Playbooks · Commands · Signals"]
    B --> C["Decide\npreserve · compile · reference · runtime · discard"]
    C --> D["Compile\nPortable Skills from real workflows"]
    D --> E["Workspace\nhost-workspace-operator for read/write/shell/Python"]
    E --> F["Execute\nPython verification with real evidence"]
    F --> G["Design\nPlugin experience and public surface"]
    G --> H["Brand\nSVG identity — light + dark + icon"]
    H --> I["List\nPlugin Directory metadata and reviewer pack"]
    I --> J["Prove\nTests → Preflight → Deterministic ZIP → Clean extraction"]
    J --> K["Release\nVerified ZIP + SHA256SUMS on GitHub"]
```

## Goal

Make useful agentic workflows easier for other people to discover and use without stripping away the checks that make them reliable.

A good conversion should leave users with a Plugin that can understand the job, inspect the relevant workspace, make only authorized changes, execute real verification when tools are available, explain what it actually did, and package the result cleanly for ChatGPT and Codex.

## Copy-in, repo-owned

You copy this template into your repo and run `./init.sh` once. From that point on the kit is yours — no external package, no upstream dependency at runtime. Edit the config, rename things, delete a skill you don't need.

```bash
# Clone into your project, then init
git clone https://github.com/imMamdouhaboammar/chatgpt-codex-plugin-autopilot.git
bash chatgpt-codex-plugin-autopilot/init.sh
```

`init.sh` will:
1. Verify Python 3 is available
2. Read your `plugin.json` and confirm the author and version
3. Count skills present in `skills/`
4. Run `self_check.py` to verify the release surface
5. Run the full test suite
6. Print ownership confirmation and next steps

After `init.sh` passes, the repository is yours. There are no upstream calls at runtime. A future packaged version (a plugin plus an installable engine) waits until the template has proven itself across a few real projects.

> **A personal note from Mamdouh Aboammar:**
> I built this for my own development work with AI coding agents. The principles and choices here reflect my own preferences and workflows — not a universal best practice. Take what's useful, change what isn't, and shape it to fit how you like to work.

---

## Author & license

**Mamdouh Aboammar** — [github.com/imMamdouhaboammar](https://github.com/imMamdouhaboammar)

© 2026 Mamdouh Aboammar. All rights reserved.
Released under the [MIT License](./LICENSE).

## Star History

<a href="https://www.star-history.com/?repos=immamdouhaboammar%2Fchatgpt-codex-plugin-autopilot&type=date&legend=top-left">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=immamdouhaboammar/chatgpt-codex-plugin-autopilot&type=date&theme=dark&legend=top-left" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/chart?repos=immamdouhaboammar/chatgpt-codex-plugin-autopilot&type=date&legend=top-left" />
   <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=immamdouhaboammar/chatgpt-codex-plugin-autopilot&type=date&legend=top-left" />
 </picture>
</a>



This repository — including all Skills, scripts, documentation, brand assets, and release tooling — is the original work of Mamdouh Aboammar. Contributions are welcome under the terms described in [CONTRIBUTING.md](./CONTRIBUTING.md).
