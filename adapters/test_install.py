"""Isolated integration tests for the shared installer."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "adapters/install.py"


@unittest.skipUnless(os.name == "posix", "Copilot adapter requires POSIX symlinks")
class CopilotInstallerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="pac-copilot-test-")
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name) / "user home"

    def run_installer(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(INSTALLER), "--copilot", "--home", str(self.home), *args],
            text=True,
            capture_output=True,
        )

    def test_check_is_read_only_then_install_is_live_and_idempotent(self):
        check = self.run_installer("--check")
        self.assertEqual(check.returncode, 1)
        self.assertFalse(self.home.exists())

        installed = self.run_installer()
        self.assertEqual(installed.returncode, 0, installed.stderr)
        copilot = self.home / ".copilot"
        self.assertEqual((copilot / "copilot-instructions.md").resolve(), ROOT / "global/AGENTS.md")
        for skill_file in (ROOT / "global/skills").glob("*/SKILL.md"):
            skill_link = copilot / "skills" / skill_file.parent.name
            self.assertEqual(skill_link.resolve(), skill_file.parent)

        checked = self.run_installer("--check")
        self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)
        repeated = self.run_installer()
        self.assertEqual(repeated.returncode, 0, repeated.stderr)

    def test_conflicting_user_instruction_is_preserved(self):
        copilot = self.home / ".copilot"
        copilot.mkdir(parents=True)
        instructions = copilot / "copilot-instructions.md"
        instructions.write_text("user-owned instructions\n", encoding="utf-8")

        result = self.run_installer()

        self.assertEqual(result.returncode, 1)
        self.assertIn("CONFLICT", result.stdout)
        self.assertEqual(instructions.read_text(encoding="utf-8"), "user-owned instructions\n")


if __name__ == "__main__":
    unittest.main()