import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

COMMAND = str(Path(__file__).resolve().parent.parent / "prompter")


class Verbs(unittest.TestCase):
    def run_in(self, home, *args):
        env = {"HOME": home, "PATH": os.environ["PATH"]}
        return subprocess.run([sys.executable, COMMAND, *args], capture_output=True, text=True, env=env, cwd=home)

    def test_install_never_overwrites_and_json_answers(self):
        with tempfile.TemporaryDirectory() as home:
            self.assertEqual(self.run_in(home, "install").returncode, 0)
            path = Path(self.run_in(home, "config", "--path").stdout.strip())
            toml = sys.version_info >= (3, 11)
            self.assertEqual(path, Path(home, ".config/prompter/config.toml" if toml else ".config/prompter/config.json"))
            mine = 'screen = "mine"\n' if toml else '{"screen": "mine"}\n'
            path.write_text(mine)
            self.run_in(home, "install")
            self.assertEqual(path.read_text(), mine)
            self.assertEqual(json.loads(self.run_in(home, "status", "--json").stdout)["units"], [])
            self.assertTrue(json.loads(self.run_in(home, "doctor", "--json").stdout))

    def test_an_earlier_config_json_stays_in_use(self):
        with tempfile.TemporaryDirectory() as home:
            old = Path(home, ".config/prompter/config.json")
            old.parent.mkdir(parents=True)
            old.write_text('{"screen": "U2720Q"}')
            self.run_in(home, "install")
            self.assertEqual(self.run_in(home, "config", "--path").stdout.strip(), str(old))
            self.assertIn("U2720Q", self.run_in(home, "config").stdout)


if __name__ == "__main__":
    unittest.main()
