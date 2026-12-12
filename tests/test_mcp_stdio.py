import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(importlib.util.find_spec("mcp"), "install the optional MCP SDK")
class StdioTests(unittest.IsolatedAsyncioTestCase):
    async def test_protocol(self):
        from mcp import ClientSession, StdioServerParameters
        from mcp.client.stdio import stdio_client
        with tempfile.TemporaryDirectory() as tmp:
            work = Path(tmp)
            package = work / "package"
            package.mkdir()
            import zipfile
            subprocess.run([sys.executable, ROOT / "scripts/build_release.py", "--out-dir", tmp],
                           capture_output=True, check=True)
            archive = next(work.glob("*.zip"))
            with zipfile.ZipFile(archive) as z:
                z.extractall(package)
            server = StdioServerParameters(command=sys.executable, args=[
                str(ROOT / "scripts/autopilot_mcp.py"), "--root", str(work)])
            async with stdio_client(server) as streams, ClientSession(*streams) as session:
                await session.initialize()
                tools = (await session.list_tools()).tools
                self.assertEqual({t.name for t in tools}, {
                    "discover_repo", "validate_plugin", "check_runtime", "review_plugin", "verify_zip", "compare_zips"})
                for tool in tools:
                    self.assertTrue(tool.annotations.readOnlyHint)
                    self.assertFalse(tool.annotations.openWorldHint)
                for name, args in [
                    ("discover_repo", {"path": "package"}),
                    ("validate_plugin", {"path": "package"}),
                    ("review_plugin", {"path": "package"}),
                    ("check_runtime", {"path": "package"}),
                    ("verify_zip", {"path": archive.name}),
                    ("compare_zips", {"baseline": archive.name, "candidate": archive.name})]:
                    result = await session.call_tool(name, args)
                    self.assertFalse(result.isError, result.content)
                    data = result.structuredContent
                    self.assertTrue(data["ok"], data)
                    if name == "compare_zips":
                        self.assertEqual(data["changes"]["modified"], [])
                (work / "alias").symlink_to(ROOT, target_is_directory=True)
                for path in ("..", str(ROOT), "alias", "package/../package"):
                    self.assertTrue((await session.call_tool("discover_repo", {"path": path})).isError)
                bad = await session.call_tool("verify_zip", {"path": archive.name, "sha256": "0"*64})
                self.assertTrue(bad.isError)
