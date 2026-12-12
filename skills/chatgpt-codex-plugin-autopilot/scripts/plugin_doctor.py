#!/usr/bin/env python3
"""Check local vs public runtime compatibility without contacting any server."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from validate_plugin import PORTABLE_SCHEMA, _load_json_package_file, _public_https, _validate_mcp_manifest


def mapping(value):
    return value if isinstance(value, dict) else {}


def check_auth(entry, label, errors):
    extension = mapping(mapping(entry.get("extensions")).get("com.openai"))
    auth = mapping(extension.get("auth"))
    kind = auth.get("type")
    if kind not in ("none", "mixed", "oauth"):
        errors.append(f"{label}: set extensions.com.openai.auth.type to none, mixed or oauth")
    elif kind != "none":
        client = mapping(auth.get("client"))
        mode = client.get("mode")
        if mode not in ("provided", "dcr", "cimd"):
            errors.append(f"{label}: invalid auth.client.mode")
        if mode == "provided" and not str(client.get("clientId") or "").strip():
            errors.append(f"{label}: missing auth.client.clientId")
        for key in ["authorizationUrl", "tokenUrl"] + (["registrationUrl"] if mode == "dcr" else []):
            _public_https(auth.get(key) or "", f"{label}.auth.{key}", errors)


def diagnose(root: Path, target="public", existing_skills_only=False):
    root = root.resolve()
    errors, warnings, inventory = [], [], []
    portable = (root / "plugin.json").exists()
    manifest = root / ("plugin.json" if portable else ".codex-plugin/plugin.json")
    data = _load_json_package_file(root, manifest, errors)
    if portable and data.get("$schema") != PORTABLE_SCHEMA:
        errors.append("Unknown Agent Plugins schema")
    if portable and (root / ".codex-plugin").exists():
        errors.append("Choose a single manifest layout")
    if target == "public" and ("hooks" in data or (root / "hooks").exists() or (root / "hooks.json").exists()):
        errors.append("Remove lifecycle hooks from the public artifact")
    filename = "mcp.json" if portable else ".mcp.json"
    if (root / (".mcp.json" if portable else "mcp.json")).exists():
        errors.append(f"Use only {filename} for this layout")
    has_config = (root / filename).exists()
    if not portable and (has_config or "mcpServers" in data):
        if data.get("mcpServers") != "./.mcp.json" or not has_config:
            errors.append("Codex requires a matching ./.mcp.json file and manifest declaration")
    if has_config:
        config = _load_json_package_file(root, root / filename, errors, filename)
        if portable and config.get("$schema") != PORTABLE_SCHEMA.replace("plugin.schema", "mcp.schema"):
            errors.append("Missing or unsupported portable MCP schema")
        servers = mapping(config.get("mcpServers"))
        _validate_mcp_manifest({"mcpServers": servers}, errors, warnings)
        if existing_skills_only and target == "public":
            errors.append("An existing Skills-only directory listing cannot add an MCP server")
        if target == "public" and len(servers) != 1:
            errors.append("The public remote MCP profile expects one server")
        for name, raw in servers.items():
            entry = mapping(raw)
            local = "command" in entry
            transport = "stdio" if local else "streamable-http"
            if local == ("url" in entry):
                errors.append(f"{name}: choose exactly one of command or url")
            if portable and entry.get("type") != transport:
                errors.append(f"{name}: expected type {transport} for this profile")
            if target == "public":
                if local:
                    errors.append(f"{name}: use the local profile for stdio")
                else:
                    _public_https(entry.get("url") or "", name, errors)
                    check_auth(entry, name, errors)
            inventory.append({"name": name, "transport": transport})
    return {"ok": not errors, "format": "portable" if portable else "codex",
            "target": target, "servers": inventory, "errors": errors, "warnings": warnings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--target", choices=("local", "public"), default="public")
    parser.add_argument("--existing-skills-only", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    report = diagnose(args.root, args.target, args.existing_skills_only)
    print(json.dumps(report, indent=2, sort_keys=True) if args.json else
          ("PASS" if report["ok"] else "\n".join(report["errors"])))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
