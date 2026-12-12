#!/usr/bin/env python3
"""Inspect and compare plugin ZIPs without running code from either package."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
from pathlib import Path
import stat
import sys
import tempfile
import unicodedata
import zipfile

sys.dont_write_bytecode = True
from package_plugin import MAX_ARCHIVE
from validate_plugin import MAX_ENTRIES, MAX_MEMBER, MAX_MEMBER_PATH, MAX_TOTAL, sensitive_path, CREDENTIAL, validate_plugin


def check_members(entries):
    if len(entries) > MAX_ENTRIES or sum(e.file_size for e in entries) > MAX_TOTAL:
        raise ValueError("archive exceeds package limits")
    seen = set()
    paths = {}
    for entry in entries:
        name = entry.filename
        parts = name.removesuffix("/").split("/")
        kind = stat.S_IFMT(entry.external_attr >> 16)
        if (sensitive_path(Path(name)) or entry.orig_filename != name or len(name.encode()) > MAX_MEMBER_PATH
                or any(ord(c) < 32 or c in "\\:" for c in name)
                or any(p in ("", ".", "..") or p.endswith((" ", ".")) for p in parts)
                or entry.file_size > MAX_MEMBER or (entry.is_dir() and entry.file_size)
                or kind not in (0, stat.S_IFDIR if entry.is_dir() else stat.S_IFREG)
                or entry.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                or entry.flag_bits & 1 or name in seen):
            raise ValueError(f"unsafe ZIP member: {name!r}")
        seen.add(name)
        for i in range(1, len(parts) + 1):
            path = "/".join(parts[:i])
            key = unicodedata.normalize("NFC", path).casefold()
            node = (path, i < len(parts) or entry.is_dir())
            if paths.setdefault(key, node) != node:
                raise ValueError(f"unsafe ZIP path collision: {name!r}")


def inspect_archive(archive, expected=None):
    with archive.open("rb") as stream:
        data = stream.read(MAX_ARCHIVE + 1)
    if len(data) > MAX_ARCHIVE:
        raise ValueError("archive exceeds compressed size limit")
    digest = hashlib.sha256(data).hexdigest()
    if expected is not None and expected.lower() != digest:
        raise ValueError("SHA256 mismatch")
    files = {}
    with tempfile.TemporaryDirectory() as temp, zipfile.ZipFile(io.BytesIO(data)) as z:
        check_members(z.infolist())
        for item in z.infolist():
            target = Path(temp) / item.filename
            if item.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            content = z.read(item)
            if CREDENTIAL.search(content):
                raise ValueError("Possible credential detected before writing ZIP member")
            if len(content) != item.file_size:
                raise ValueError("inconsistent member size")
            with target.open("xb") as output:
                output.write(content)
            files[item.filename] = {
                "sha256": hashlib.sha256(content).hexdigest(),
                "bytes": len(content),
                "executable": bool((item.external_attr >> 16) & 0o111),
            }
        report = validate_plugin(temp)
        if not report["ok"]:
            raise ValueError("; ".join(report["errors"]))
    result = {key: report[key] for key in ("name", "version", "architecture", "warnings", "format")}
    return dict(result, ok=True, sha256=digest, skills=sorted(report["skills"]), files=files)


def compare(old, new):
    before, after = old["files"], new["files"]
    removed = sorted(set(old["skills"]) - set(new["skills"]))
    reasons = [f"removed skill {name}" for name in removed]
    for key in ("name", "architecture", "format"):
        if old[key] != new[key]:
            reasons.append(f"{key} changed from {old[key]} to {new[key]}")
    return {
        "baselineVersion": old["version"], "baselineSha256": old["sha256"],
        "added": sorted(after.keys() - before.keys()),
        "removed": sorted(before.keys() - after.keys()),
        "modified": sorted(k for k in before.keys() & after.keys() if before[k] != after[k]),
        "addedSkills": sorted(set(new["skills"]) - set(old["skills"])),
        "removedSkills": removed, "breaking": reasons,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--sha256")
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--fail-on-breaking", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        if args.fail_on_breaking and not args.baseline:
            raise ValueError("--fail-on-breaking requires --baseline")
        report = inspect_archive(args.archive, args.sha256)
        if args.baseline:
            changes = compare(inspect_archive(args.baseline), report)
            report["changes"] = changes
            if args.fail_on_breaking and changes["breaking"]:
                report.update(ok=False, errors=changes["breaking"])
    except Exception as exc:
        report = {"ok": False, "errors": [str(exc)]}
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    elif not report["ok"]:
        print(json.dumps(report["errors"]), file=sys.stderr)
    else:
        print(f"PASS {report['name']} {report['version']} sha256={report['sha256']}")
        if "changes" in report:
            print(json.dumps(report["changes"], indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
