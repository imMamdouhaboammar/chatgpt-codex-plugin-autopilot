# Privacy

Last updated 2026-12-12

The distributed ZIPs contain Skills only. The source checkout also offers an optional local stdio MCP adapter. It reads the selected workspace and returns file names, validation findings and hashes to the connected client, whose retention policy applies. It does not operate a publisher-hosted backend, user account service, telemetry collector, analytics endpoint, advertising service, or remote data store.

## Data collected by the publisher

None through the Plugin itself. The publisher does not receive, store, sell, or retain prompts, repository contents, source code, credentials, or generated release artifacts through a Plugin Autopilot service because no such service is operated.

## Data used during a workflow

When a user asks ChatGPT or Codex to inspect a repository, file, build output, or connected developer tool, that material may be processed by the host and by tools the user or workspace has made available. Plugin Autopilot provides instructions for that workflow but does not create an additional network destination for the data.

Users should not place reusable secrets in plugin manifests, Skill files, release archives, support reports, or public test fixtures. Credentials required by external services should remain in the host's approved credential store, environment variables, or CI secret storage.

## Third-party services

ChatGPT, Codex, GitHub, CI providers, registries, hosting services, or other tools a user chooses to invoke are separate services with their own terms and privacy practices. Plugin Autopilot does not silently connect to those services on its own.

## Retention

Publisher retention through Plugin Autopilot: none. Files or logs created in the user's repository, local environment, ChatGPT/Codex host, CI provider, or connected service follow that environment's retention settings and are outside this repository's control.

## User controls

Users can stop using, disable, or uninstall the Plugin and can revoke access to any connected tools through the relevant host or service. Repository artifacts produced by the workflow remain under the user's repository and filesystem controls.

For privacy questions or a suspected documentation mismatch, use the public support channel described in `SUPPORT.md` without posting credentials or private repository contents.

## Review inputs and reports

Use a sanitized working copy. File names, contributor names, email addresses and paths in supplied files can identify people. Keep payment data, health records, government identifiers, credentials and unrelated personal data out of the workspace. The scanner checks common sensitive paths before reading and looks for credential patterns in staged files. It can miss sensitive data. Review reports include locations and rule identifiers, so redact identifying paths before sharing.

The optional review service processes requests locally and returns findings to the connected client. It does not retain a publisher-side copy. Guideline comparison reads files supplied by the user. You can delete local reports and disconnect the adapter with `codex mcp remove plugin-autopilot`. If you choose to open a public GitHub issue, its content is visible to others and subject to GitHub retention and deletion controls.
