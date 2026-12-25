import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from cli_source import REPO
from clients.cli.next_line import quote
from launcher import prevue_plan, seats, server_records
from launcher.runtime import toolchain


@unittest.skipUnless(os.name == "nt", "Windows launcher")
class Windows(unittest.TestCase):
    def test_process_probe_does_not_terminate_child(self):
        with subprocess.Popen([sys.executable, "-c", "import sys; sys.stdin.read()"], stdin=subprocess.PIPE) as child:
            try:
                self.assertEqual(server_records.signal0(child.pid), "ok")
                self.assertIsNone(child.poll())
            finally:
                child.communicate(timeout=5)
            self.assertEqual(server_records.signal0(child.pid), "esrch")

    def test_project_and_dump_select_same_server(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "예제 앱"
            module = repo / "feature" / "home"
            module.mkdir(parents=True)
            (repo / "gradlew.bat").touch()
            (module / "build.gradle.kts").touch()
            self.assertEqual(seats.repo_root(str(module)), str(repo))
            self.assertEqual(prevue_plan.module_of(str(repo), str(module)), ":feature:home")
            key = seats.repo_key(repo)
            self.assertFalse(set(key) & set(":/\\"))
            dump = Path(tmp) / ".prevue" / "projects" / key / "home-debug.json"
            dump.parent.mkdir(parents=True)
            dump.touch()
            self.assertEqual(seats.key_of([str(dump)]), key)
            self.assertEqual(seats.key_of_status(json.dumps({"overlay": str(dump.parent / "server")})), key)

    def test_classpath_keeps_drive_letters(self):
        dist = REPO / "plugin"
        jars = toolchain(dist)["PREVUE_CP"].split(os.pathsep)
        self.assertEqual(Path(jars[0]), dist / "server/prevue.jar")
        self.assertGreater(len(jars), 1)
        self.assertTrue(all(Path(jar).is_absolute() for jar in jars))

    def test_powershell_paths(self):
        self.assertEqual(quote(r"C:\Study App\Kim's.kt"), r"'C:\Study App\Kim''s.kt'")

    def test_mcp_stdio(self):
        request = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
        result = subprocess.run([str(REPO / "plugin/bin/prevue-mcp.cmd")], input=json.dumps(request) + "\n",
                                capture_output=True, encoding="utf-8", check=True, timeout=15)
        names = {item["name"] for item in json.loads(result.stdout)["result"]["tools"]}
        self.assertTrue({"show", "board", "warmup"} <= names)
