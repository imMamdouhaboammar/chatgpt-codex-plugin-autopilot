#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

from self_check import ROOT, SKILL_REL, stage_plugin, validate_stage


def build(out_dir: Path, layout: str = "codex") -> dict:
    manifest = json.loads((ROOT / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
    version = manifest["version"]
    out_dir.mkdir(parents=True, exist_ok=True)
    suffix = "-portable" if layout == "portable" else ""
    archive = out_dir / f"chatgpt-codex-plugin-autopilot-{version}{suffix}.zip"
    with tempfile.TemporaryDirectory(prefix="plugin-autopilot-release-") as temp:
        stage = stage_plugin(Path(temp) / "plugin")
        validate_stage(stage)
        if layout == "portable":
            if any(key in manifest for key in ("hooks", "apps", "mcpServers")):
                raise ValueError("Cannot convert a runtime-backed plugin to a Skills-only package")
            portable = {key: manifest[key] for key in ("name", "version", "description", "author",
                        "homepage", "repository", "license", "keywords") if key in manifest}
            portable["$schema"] = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
            (stage / ".codex-plugin/plugin.json").unlink()
            (stage / ".codex-plugin").rmdir()
            (stage / "plugin.json").write_text(json.dumps(portable, sort_keys=True, indent=2) + "\n")
            validate_stage(stage)
        reviewer = ROOT / SKILL_REL / "scripts/review_plugin.py"
        review = subprocess.run(
            ["python3", str(reviewer), str(stage), "--evaluate", "--existing-skills-only"],
            text=True, capture_output=True,
        )
        if review.returncode:
            raise RuntimeError(review.stdout or review.stderr)
        packager = ROOT / SKILL_REL / "scripts/package_plugin.py"
        proc = subprocess.run(
            ["python3", str(packager), str(stage), str(archive), "--json"],
            text=True, capture_output=True,
        )
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr or proc.stdout)
        package_report = json.loads(proc.stdout)
        verifier = ROOT / SKILL_REL / "scripts/verify_archive.py"
        verified = subprocess.run(
            ["python3", str(verifier), str(archive), "--sha256", package_report["sha256"], "--json"],
            capture_output=True, text=True,
        )
        if verified.returncode:
            raise RuntimeError(verified.stderr or verified.stdout)
        inventory = out_dir / f"inventory{suffix}.json"
        inventory.write_text(verified.stdout, encoding="utf-8")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    if digest != package_report["sha256"]:
        raise RuntimeError("packager SHA256 does not match final archive")
    sums = out_dir / f"SHA256SUMS{suffix}"
    inventory_hash = hashlib.sha256(inventory.read_bytes()).hexdigest()
    sums.write_text(f"{digest}  {archive.name}\n{inventory_hash}  {inventory.name}\n", encoding="utf-8")
    return {
        "ok": True,
        "version": version,
        "format": layout,
        "archive": str(archive),
        "sha256": digest,
        "checksums": str(sums),
        "inventory": str(inventory),
        "review": json.loads(review.stdout),
        "bytes": archive.stat().st_size,
        "entries": package_report["entries"],
        "skills": package_report["skills"],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default="dist")
    parser.add_argument("--format", choices=["codex", "portable"], default="codex")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        report = build(Path(args.out_dir).expanduser().resolve(), args.format)
    except Exception as exc:
        if args.json:
            print(json.dumps({"ok": False, "errors": [str(exc)]}, indent=2, sort_keys=True))
        else:
            print(f"release build: FAIL: {exc}")
        return 1
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(f"release build: PASS {report['archive']} sha256={report['sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
