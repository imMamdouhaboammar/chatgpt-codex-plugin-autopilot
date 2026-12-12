import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "skills/chatgpt-codex-plugin-autopilot/scripts/verify_archive.py"


class ArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        subprocess.run(["python3", "scripts/build_release.py", "--out-dir", temp.name],
                       cwd=ROOT, check=True, capture_output=True)
        cls.archive = next(cls.root.glob("*.zip"))

    def check(self, *args, ok=True):
        proc = subprocess.run(["python3", CLI, *args, "--json"], text=True, capture_output=True)
        self.assertTrue(proc.stdout, proc.stderr)
        report = json.loads(proc.stdout)
        self.assertEqual(proc.returncode, 0 if ok else 1, report)
        self.assertEqual(report["ok"], ok)
        return report

    def test_inventory(self):
        digest = hashlib.sha256(self.archive.read_bytes()).hexdigest()
        report = self.check(self.archive, "--sha256", digest)
        self.assertEqual(len(report["skills"]), 10)
        self.assertIn("LICENSE", report["files"])
        self.assertEqual(report, self.check(self.archive))

    def test_digest_mismatch(self):
        self.assertIn("SHA256", str(self.check(self.archive, "--sha256", "0"*64, ok=False)))

    def test_change_policy(self):
        other = self.root / "other.zip"
        with zipfile.ZipFile(self.archive) as src, zipfile.ZipFile(other, "w") as dst:
            for item in src.infolist():
                if not item.filename.startswith("skills/submission-pack-builder/"):
                    dst.writestr(item, b"changed" if item.filename == "LICENSE" else src.read(item))
            dst.writestr("NOTICE", b"new")
        delta = self.check(other, "--baseline", self.archive)["changes"]
        self.assertEqual(delta["removedSkills"], ["submission-pack-builder"])
        self.assertEqual(delta["added"], ["NOTICE"])
        self.assertEqual(delta["modified"], ["LICENSE"])
        self.check(other, "--baseline", self.archive, "--fail-on-breaking", ok=False)
        self.check(self.archive, "--baseline", other, "--fail-on-breaking")

    def test_ambiguous_paths(self):
        bad = self.root / "bad.zip"
        for name in ["../outside", "x\\y", "C:/file", "/root", "a/./b", "license", "link"]:
            with self.subTest(name=name):
                with zipfile.ZipFile(bad, "w") as out:
                    out.writestr("LICENSE", b"x")
                    item = zipfile.ZipInfo(name)
                    if name == "link":
                        item.external_attr = 0o120777 << 16
                    out.writestr(item, b"x")
                self.assertIn("unsafe", str(self.check(bad, ok=False)))

    def test_invalid_plugin(self):
        bad = self.root / "empty.zip"
        with zipfile.ZipFile(bad, "w"):
            pass
        self.check(bad, ok=False)

    def test_release_metadata_matches_manifest(self):
        version = json.loads((ROOT / ".codex-plugin/plugin.json").read_text())["version"]
        for rel in ("package.json", ".skills.json", ".well-known/ai-plugin.json",
                    "submission/listing.json", "submission/reviewer-packet.json"):
            doc = json.loads((ROOT / rel).read_text())
            self.assertEqual(doc.get("plugin", doc)["version"], version, rel)
