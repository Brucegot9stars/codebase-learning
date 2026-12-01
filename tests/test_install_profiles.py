from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from scripts.validate_skill import find_bash


ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / ".agents" / "skills" / "codebase-learning-analyzer"
PROFILE_DIRECTORIES = {
    "codex": ".agents",
    "claude": ".claude",
    "pi": ".agents",
    "workbuddy": ".workbuddy",
    "shared": ".agents",
}


BASH = find_bash()
POWERSHELL = shutil.which("pwsh") or shutil.which("powershell")
BASH_INSTALLER = [BASH, (ROOT / "scripts" / "install.sh").as_posix(), "--source", SKILL_DIR.as_posix()]
POWERSHELL_INSTALLER = [
    POWERSHELL, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
    str(ROOT / "scripts" / "install.ps1"), "-Source", str(SKILL_DIR),
]


class InstallProfilesTests(unittest.TestCase):
    def run_installer(self, command, cwd, env, expected=0):
        result = subprocess.run(
            command,
            cwd=cwd,
            env=env,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, expected, output)
        return output

    def check_project_profiles(self, command, agent_flag):
        with tempfile.TemporaryDirectory(prefix="codebase-profiles-") as temporary:
            root = Path(temporary)
            env = dict(os.environ, CODEBASE_LEARNING_REPO_URL=str(root / "unused-repo"))
            for agent, directory in PROFILE_DIRECTORIES.items():
                with self.subTest(agent=agent):
                    project = root / agent
                    project.mkdir()
                    self.run_installer(command + [agent_flag, agent], project, env)
                    manifest = project / directory / "skills" / SKILL_DIR.name / "SKILL.md"
                    self.assertEqual(manifest.read_bytes(), (SKILL_DIR / "SKILL.md").read_bytes())

    @unittest.skipUnless(BASH, "Bash is unavailable")
    def test_bash_project_profiles(self):
        self.check_project_profiles(BASH_INSTALLER, "--agent")

    @unittest.skipUnless(POWERSHELL, "PowerShell is unavailable")
    def test_powershell_project_profiles(self):
        self.check_project_profiles(POWERSHELL_INSTALLER, "-Agent")

    @unittest.skipUnless(BASH or POWERSHELL, "No installer shell is available")
    def test_existing_install_lock_blocks_force_and_is_preserved(self):
        with tempfile.TemporaryDirectory(prefix="codebase-lock-test-") as temporary:
            root = Path(temporary)
            dest = root / "skills"
            lock = dest / ".codebase-install.lock"
            lock.mkdir(parents=True)
            env = os.environ.copy()
            for shell, command in [
                ("bash", BASH_INSTALLER + ["--dest", dest.as_posix(), "--force"]),
                ("powershell", POWERSHELL_INSTALLER + ["-Dest", str(dest), "-Force"]),
            ]:
                if command[0]:
                    with self.subTest(shell=shell):
                        output = self.run_installer(command, root, env, expected=1)
                        self.assertIn("Could not acquire install lock", output)
                        self.assertTrue(lock.is_dir())
                        self.assertEqual(list(dest.iterdir()), [lock])

    @unittest.skipUnless(BASH, "Bash is unavailable")
    def test_bash_source_at_project_target_falls_back_to_user_scope(self):
        with tempfile.TemporaryDirectory(prefix="codebase-scope-") as temporary:
            root = Path(temporary)
            project = root / "project"
            home = root / "home"
            home.mkdir()
            source = project / ".agents" / "skills" / SKILL_DIR.name
            shutil.copytree(SKILL_DIR, source)
            env = dict(os.environ, HOME=home.as_posix(), USERPROFILE=str(home))
            command = [
                BASH,
                (ROOT / "scripts" / "install.sh").as_posix(),
                "--source",
                ".",
                "--agent",
                "pi",
            ]
            output = self.run_installer(command, project, env)
            self.assertIn("Scope: user", output)
            manifest = home / ".agents" / "skills" / SKILL_DIR.name / "SKILL.md"
            self.assertEqual(manifest.read_bytes(), (source / "SKILL.md").read_bytes())
