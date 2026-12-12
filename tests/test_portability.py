import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "skills/chatgpt-codex-plugin-autopilot/scripts"
SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"


class PortableTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "fixture"
        skill = self.root / "skills/hello"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("---\nname: hello\ndescription: Use when greeting a visitor\n---\nGreet the visitor.")
        self.manifest = self.root / "plugin.json"
        self.data = {"$schema": SCHEMA, "name": "hello.world", "version": "1.0.0", "description": "Greet visitors"}
        self.manifest.write_text(json.dumps(self.data))

    def cli(self, name, *args, ok=True):
        p = subprocess.run([sys.executable, TOOLS / (name + ".py"), *args, "--json"],
                           text=True, capture_output=True)
        self.assertTrue(p.stdout, p.stderr)
        report = json.loads(p.stdout)
        self.assertEqual(p.returncode, 0 if ok else 1, report)
        return report

    def test_round_trip(self):
        self.assertEqual(self.cli("analyze_repo", self.root)["manifest"]["format"], "portable")
        dest = self.root.parent / "hello.zip"
        self.cli("package_plugin", self.root, dest)
        result = self.cli("verify_archive", dest)
        self.assertEqual(result["format"], "portable")
        self.assertEqual(result["skills"], ["hello"])

    def test_mixed_layout(self):
        (self.root / ".codex-plugin").mkdir()
        self.assertIn("ambiguous", str(self.cli("validate_plugin", self.root, ok=False)))

    def test_schema(self):
        for field, value in [("$schema", "unknown"), ("name", "A_B"), ("skills", "./skills/"),
                             ("extensions", {"x": 1}), ("author", {"token": "x"})]:
            with self.subTest(field=field):
                self.manifest.write_text(json.dumps({**self.data, field: value}))
                self.cli("validate_plugin", self.root, ok=False)

    def test_mcp_policy(self):
        path = self.root / "mcp.json"
        entry = {"type": "streamable-http", "url": "https://demo.example.org/mcp"}
        config = {"$schema": SCHEMA.replace("plugin.schema", "mcp.schema"), "mcpServers": {"demo": entry}}
        path.write_text(json.dumps(config))
        self.assertEqual(self.cli("analyze_repo", self.root)["architecture"]["recommended"], "hybrid")
        self.assertIn("auth", str(self.cli("plugin_doctor", self.root, ok=False)))
        entry["extensions"] = {"com.openai": {"auth": {"type": "none"}}}
        path.write_text(json.dumps(config))
        self.cli("plugin_doctor", self.root)
        self.cli("plugin_doctor", self.root, "--existing-skills-only", ok=False)
        self.cli("validate_plugin", self.root, ok=False)

    def test_hooks_and_stdio_not_public(self):
        (self.root / "hooks").mkdir()
        (self.root / "hooks/hooks.json").write_text("{}")
        self.cli("plugin_doctor", self.root, ok=False)
        self.cli("plugin_doctor", self.root, "--target", "local")

    def test_action_uses_trusted_tools(self):
        scripts = self.root / "scripts"
        scripts.mkdir()
        for name in ("self_check.py", "build_release.py"):
            (scripts / name).write_text("raise SystemExit(3)")
        dest = self.root.parent / "out"
        p = subprocess.run([sys.executable, ROOT / "scripts/action_entrypoint.py", "--path", self.root,
                            "--action", "auto", "--output-dir", dest, "--fail-on-error", "true"],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr + p.stdout)
        self.assertTrue((dest / "hello.world-1.0.0.zip").exists())

    def test_portable_build(self):
        dest = self.root.parent / "portable"
        p = subprocess.run([sys.executable, ROOT / "scripts/build_release.py", "--format", "portable",
                            "--out-dir", dest, "--json"], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr + p.stdout)
        result = json.loads(p.stdout)
        self.assertEqual(result["format"], "portable")
        report = self.cli("verify_archive", result["archive"])
        self.assertIn("plugin.json", report["files"])
        self.assertNotIn(".codex-plugin/plugin.json", report["files"])
        self.assertIn("plugin-runtime-auditor", report["skills"])

    def test_oauth_and_local_profiles(self):
        entry = {"type": "stdio", "command": "python3"}
        config = {"$schema": SCHEMA.replace("plugin.schema", "mcp.schema"), "mcpServers": {"local": entry}}
        path = self.root / "mcp.json"
        path.write_text(json.dumps(config))
        self.cli("plugin_doctor", self.root, "--target", "local")
        self.cli("plugin_doctor", self.root, ok=False)
        auth = {"type": "mixed", "client": {"mode": "dcr"},
                "authorizationUrl": "https://auth.example.org/authorize",
                "tokenUrl": "https://auth.example.org/token"}
        entry.clear()
        entry.update(type="streamable-http", url="https://api.example.org/mcp",
                     extensions={"com.openai": {"auth": auth}})
        path.write_text(json.dumps(config))
        self.assertIn("registrationUrl", str(self.cli("plugin_doctor", self.root, ok=False)))
        auth["registrationUrl"] = "https://auth.example.org/register"
        path.write_text(json.dumps(config))
        self.cli("plugin_doctor", self.root)
