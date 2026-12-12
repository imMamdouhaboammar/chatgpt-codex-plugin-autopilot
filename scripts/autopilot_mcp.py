#!/usr/bin/env python3
"""Optional local MCP adapter. Only expose a workspace selected at launch."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
from typing import Any, Literal

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/chatgpt-codex-plugin-autopilot/scripts"))
from analyze_repo import analyze
from plugin_doctor import diagnose
from review_plugin import review
from validate_plugin import validate_plugin as validate
from verify_archive import compare, inspect_archive


def create_server(root: Path):
    root = root.resolve(strict=True)
    if not root.is_dir() or root == root.parent:
        raise ValueError("Choose one workspace directory")
    server = FastMCP("Plugin Autopilot", log_level="WARNING")
    read = ToolAnnotations(readOnlyHint=True, destructiveHint=False, idempotentHint=True, openWorldHint=False)

    def resolve(path, archive=False):
        relative = Path(path)
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("Use a workspace-relative path")
        node = root
        for part in relative.parts:
            node = node / part
            if node.is_symlink():
                raise ValueError("Symlinks are outside the workspace policy")
        if not node.resolve(strict=True).is_relative_to(root):
            raise ValueError("Outside workspace")
        if archive:
            if not node.is_file() or node.suffix.lower() != ".zip":
                raise ValueError("Expected a ZIP file")
        elif not node.is_dir():
            raise ValueError("Expected a directory")
        return node

    @server.tool(annotations=read)
    def discover_repo(path: str = ".") -> dict[str, Any]:
        """Summarize repository workflows and show the first 25 ranked candidates."""
        report = analyze(resolve(path))
        report["candidates"] = report["candidates"][:25]
        return {"ok": True, **report}

    @server.tool(annotations=read)
    def validate_plugin(path: str = ".") -> dict[str, Any]:
        """Check a staged plugin directory against the release profile."""
        report = validate(str(resolve(path)))
        report.pop("pluginRoot", None)
        return report

    @server.tool(annotations=read)
    def check_runtime(path: str = ".", target: Literal["local", "public"] = "public",
                      existing_skills_only: bool = False) -> dict[str, Any]:
        """Inspect MCP transport, auth declarations and hook policy offline."""
        return diagnose(resolve(path), target, existing_skills_only)

    @server.tool(annotations=read)
    def review_plugin(path: str = ".", existing_skills_only: bool = False) -> dict[str, Any]:
        """Check a staged package offline and list unresolved manual review items."""
        return review(resolve(path), existing_skills_only)

    @server.tool(annotations=read)
    def verify_zip(path: str, sha256: str | None = None) -> dict[str, Any]:
        """Verify a workspace ZIP and optionally match a trusted SHA256."""
        report = inspect_archive(resolve(path, True), sha256)
        report["fileCount"] = len(report.pop("files"))
        return report

    @server.tool(annotations=read)
    def compare_zips(baseline: str, candidate: str) -> dict[str, Any]:
        """Compare two verified archives for file and compatibility changes."""
        old = inspect_archive(resolve(baseline, True))
        new = inspect_archive(resolve(candidate, True))
        changes = compare(old, new)
        return {"ok": True, "compatible": not changes["breaking"], "changes": changes}

    return server


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    create_server(parser.parse_args().root).run(transport="stdio")
