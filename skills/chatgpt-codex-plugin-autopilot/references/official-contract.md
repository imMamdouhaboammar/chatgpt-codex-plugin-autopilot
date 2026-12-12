# Official OpenAI Plugin Contract Baseline

Checked against official OpenAI documentation on 2026-08-22. Skill YAML frontmatter error classes, archive member path limits, duplicate app reference warning severity, and dependencies.tools contract were re-checked on 2026-09-09. Re-check these pages at the start of every public plugin task because package and submission rules can change:

- https://developers.openai.com/plugins/concepts/plugins
- https://developers.openai.com/plugins/concepts/skills
- https://developers.openai.com/plugins/build/plugins
- https://developers.openai.com/plugins/deploy/submission-errors
- https://developers.openai.com/plugins/deploy/submission

Current official documentation is authoritative over this snapshot.

## 2026 distribution context

As of July 9, 2026, OpenAI's Plugin Directory is the primary discovery surface for workflow capabilities across ChatGPT and Codex. Plugins may package Skills, apps, and app templates. Skills follow the Agent Skills open standard and remain portable workflow units; apps remain the integration boundary for external data and actions.

That distinction matters during repository conversion: do not add an app or MCP dependency merely because the source repository contains API code. First decide whether the user-facing workflow actually needs external data/actions or can remain portable as a Skill.

## Plugin package shape

Every plugin uses `.codex-plugin/plugin.json` as the native manifest entry point. Only `plugin.json` belongs inside `.codex-plugin/`.

Plugin-root resources may include:

```text
.codex-plugin/plugin.json
skills/
hooks/
.app.json
.mcp.json
assets/
```

Keep declared component paths relative to the plugin root and `./`-prefixed where the manifest expects paths. `skills` points to the root `skills/` directory, `mcpServers` points to `./.mcp.json`, `apps` points to `./.app.json`, and hook paths follow the same package-relative safety rules.

Public plugins are published to the universal Plugin Directory shared by ChatGPT and Codex. Repo or personal marketplaces are authoring, testing, and private/team distribution surfaces; a local install is not evidence of public-directory acceptance.

## Skills

A Skill is an immediate child directory of `skills/` with a required regular `SKILL.md` file. Supporting files may live inside the Skill, including `scripts/`, `references/`, `assets/`, and `agents/openai.yaml`.

Files or symlinks directly under `skills/` are not imported as Skills. Plugin Autopilot treats those ignored entries as a strict-preflight failure so intended capabilities cannot silently disappear from a release artifact.

`SKILL.md` needs valid YAML front matter that parses to a mapping with non-empty string `name` and `description`, followed by non-empty instructions. Malformed YAML, a non-mapping document, wrong-typed fields, and explicit YAML tags are local preflight failures. The combined `plugin-name:skill-name` identity must fit the current limit, and Skill names must be unique within one plugin. OpenAI normalizes outer/internal whitespace during import. The Skill metadata name does not need to equal the directory name under the current documented contract.

ChatGPT and Codex initially discover Skills from metadata and load the full instructions after selection. Keep discovery copy precise and trigger-oriented rather than making every Skill generic.

## Skill agent metadata

A Skill may define `skills/<skill>/agents/openai.yaml`. This is separate from the plugin manifest `interface` and uses snake_case fields.

When the file is present, local preflight parses it as fail-closed YAML (no tags, anchors, or constructors) and then checks:

- top level is a YAML mapping
- `interface` is required
- `interface.display_name` and `interface.short_description` are required and non-empty
- `interface.icon_small` and `interface.icon_large` are optional relative asset paths
- `interface.brand_color` is an optional six-digit hex color
- `interface.default_prompt` is optional and non-empty when provided
- `policy` is optional and supports `products` plus `allow_implicit_invocation`
- `products` may contain `CHAT`, `CODEX`, or both
- `allow_implicit_invocation` is boolean
- `dependencies` is optional and currently supports `tools` (authoritative contract verified 2026-09):
  - `dependencies` must be a YAML mapping; no top-level keys other than `tools` are supported
  - `dependencies.tools` must be a YAML list of tool configuration objects
  - each item requires `type` (non-empty string); currently supported tool types include `mcp`
  - when `type` is `mcp`, `value` is required (non-empty string specifying the MCP server identifier)
  - optional tool fields: `description` (string), `transport` (e.g. `streamable_http`, `sse`), and `url` (HTTPS URL)
  - **Deterministic local checks vs. external eligibility:** Local preflight validates schema types, required keys, non-empty identifiers, and HTTPS transport URLs. Live server reachability, OAuth authorization, domain ownership verification, and directory eligibility remain external portal checks.
  - unrecognized tool keys are retained with a warning for forward compatibility

Do not put Skill interface settings in `metadata` inside `SKILL.md`; the documented interface location is `agents/openai.yaml`.

## Manifest and final-directory metadata

Use strict semver for `version`. Plugin name is limited to the current supported ASCII identifier form and length. Description and author metadata must satisfy package validation.

For final public directory submission, use the stricter listing limits rather than only package-upload limits:

- `interface.displayName`: required, one line, <= 30 characters
- `interface.shortDescription`: required, one line, <= 30 characters
- `interface.longDescription`: required, <= 4,000 characters
- `interface.developerName`: required, one line, <= 80 characters
- `interface.category`: required, supported category
- `interface.capabilities`: at most 20 items, each non-empty, one line, <= 120 characters
- `interface.defaultPrompt`: at most 3 prompts, unique after normalization, one line, <= 128 characters, no app `@mention`
- final listing URLs: HTTPS and <= 1,024 characters
- `interface.brandColor` / `brandColorDark`: optional six-digit hex colors with current contrast requirements

Website, support, privacy, and terms URLs are required for MCP-backed public submissions and optional for skills-only submissions under the current final-directory rules. For a serious skills-only product, stable accurate URLs remain a good default when the product actually has them.

## Branding and declared assets

`interface.logo` and `interface.composerIcon` are required for directory submission and must reference square images.

Supported branding formats are PNG, JPG/JPEG, WebP, and SVG. Images must stay within the current file-size and dimension limits. SVG must be valid UTF-8 XML with an `<svg>` root and numeric positive square dimensions.

Declared asset paths must:

- be strings
- be non-empty
- contain no outer whitespace or control characters
- remain relative to the plugin package
- contain no absolute path, drive prefix, or `..` traversal segment
- resolve to a real package file

Manifest branding assets should use `./`-prefixed paths. Skills-only packages must not include `interface.screenshots` (`screenshot_configuration_excluded`). MCP-backed screenshots are allowed only with custom UI; local preflight cannot prove custom UI, and when screenshots are present it requires one PNG or JPEG per starter prompt at exactly 706px wide and 400–860px tall.

## App references

`.app.json` is a compatibility mapping for registered MCP server connections. It is imported only when `plugin.json` declares:

```json
"apps": "./.app.json"
```

An undeclared root `.app.json` is ignored by the importer and must not change architecture classification. Skills-only public preflight still fails if that file would remain in the ZIP (`app_configuration_excluded`).

For local/workspace packages, `.app.json` uses a top-level `apps` object. Each alias maps to an object with a required string `id`; optional `optional` and `required` values must be booleans when supplied. The official submission error reference defines the current accepted ID families. The package/build documentation also documents current `plugin_asdk_app...` developer-mode IDs, so re-check both pages when validating a newly generated mapping.

If multiple aliases within `.app.json` reference the same valid app ID, the platform treats them as references to one app and issues a package warning (`duplicate_app_reference`). Local preflight emits a warning identifying the duplicate aliases rather than failing validation, while continuing to enforce schema rules on each declared alias.

A public skills-only submission does not publish a reference to an existing ChatGPT app. An MCP-backed public submission uses the MCP submission route and submits the MCP server integration directly.

## Bundled MCP configuration

`.mcp.json` is imported only when `plugin.json` declares:

```json
"mcpServers": "./.mcp.json"
```

An undeclared root `.mcp.json` is ignored by the importer and must not change package architecture classification. Skills-only public preflight still fails if that file would remain in the ZIP (`mcp_configuration_excluded`).

The documented bundled MCP format accepts:
- `mcpServers` object (standard/preferred camelCase for Codex/OpenAI plugins)
- `mcp_servers` object (legacy snake_case wrapper; triggers a warning recommending `mcpServers`)
- a direct server map `{ "<server-name>": { ... } }`

### Server Configuration Schema (authoritative contract verified 2026-09)

Each entry in the server map must be a configuration object specifying either a local stdio command or a remote endpoint URL:

- **Local stdio transport:**
  - `command`: required non-empty string (e.g. `npx`, `python3`, `node`)
  - `args`: optional list of strings
  - `env`: optional object with string keys and string values
- **Remote / SSE / Streamable HTTP transport:**
  - `url`: required non-empty HTTP/HTTPS URL string (remote endpoints must use `https://`; `http://` is restricted to localhost/127.0.0.1)
  - `transport`: optional string (e.g. `streamable_http`, `sse`, `http`)
  - `headers`: optional object with string keys and string values
- **Target requirement:** each server configuration must declare at least `command` or `url` (`mcp_server_target_missing`).
- **Forward compatibility:** unrecognized configuration fields are preserved with a warning.
- **Deterministic local checks vs. external eligibility:** Local preflight verifies JSON syntax, object shapes, command/url presence, arg/env types, and HTTPS transport requirements. Remote endpoint uptime, OAuth token exchanges, and live tool schemas remain runtime/submission portal gates.

## Hooks

Plugins may include lifecycle hooks. If hooks live at `./hooks/hooks.json`, default discovery may avoid a manifest `hooks` field. When the manifest declares hooks, current Codex documentation supports a path, a list of paths, an inline hooks object, or a list containing inline/path entries.

Plugin hooks are not automatically trusted merely because a plugin is installed. Keep hook commands package-relative/portable and avoid hidden telemetry, credential collection, or permission bypasses.

## Public ZIP limits and hygiene

Current public package checks include limits for archive entries, extracted size, and individual members. Keep the deterministic packager stricter than the platform where practical and reject common release contamination:

- symlinks and unsupported special files
- transient Python bytecode and cache directories
- `.DS_Store`, `Thumbs.db`, AppleDouble files
- secret-shaped configuration files
- member names containing `\`
- archive member paths exceeding 1,024 characters (`archive_member_path_too_long`)
- normalization/case path collisions
- accidental absolute local user paths
- explicitly excluded internal capabilities

Prefer archive-root layout with `.codex-plugin/` directly at ZIP root because it avoids root-wrapper ambiguity.

## Submission readiness beyond the ZIP

A package can pass upload validation and still fail final public submission.

Every public submission needs the current publisher identity, policy attestations, and safety/security review for bundled Skills.

MCP-backed final submission currently adds production-server review material including public URLs, demo evidence, exactly five positive test cases, exactly three negative test cases, release notes, domain verification, current tool scan, explicit MCP tool annotations/justifications, and reviewer credentials when OAuth applies.

Use `references/submission-checklist.md` to keep package proof separate from portal/review proof.

## Local marketplace testing

Repo-scoped and personal marketplaces can be used to test plugins before public submission. Current documentation uses `.agents/plugins/marketplace.json` for repo sources and `~/.agents/plugins/marketplace.json` for personal sources. ChatGPT installs a cached copy rather than running directly from the marketplace source, so test a fresh installed copy after changes.

Local marketplace success does not imply public Plugin Directory approval.

## December 2026 compatibility update

The nested manifest rules above apply to the Codex compatibility layout. The [portable format](https://developers.openai.com/plugins/build/plugins) uses [plugin.json](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json) at root, implicit Skills discovery and a separate [mcp.json schema](https://agent-plugins.org/schemas/1.0.0/mcp.schema.json). Package each layout separately. Keep Codex interface metadata out of portable top-level fields.

For [public submission](https://developers.openai.com/plugins/deploy/submission), remove lifecycle hooks. Check the remote server's extensions.com.openai.auth object, including its OAuth client mode when applicable. Existing public Skills-only listings cannot add MCP in an update. The optional local Codex adapter stays outside both ZIPs. Recheck these constraints before each submission.
