#!/usr/bin/env python3
"""Validate the codebase-learning-analyzer Skill package.

Standard library only. Two modes:

    python scripts/validate_skill.py                 # static structure checks
    python scripts/validate_skill.py --smoke         # + isolated install smoke test

Exit codes: 0 = pass, 1 = validation failure, 2 = argument/environment error.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Callable, Iterable

REQUIRED_FILES = (
    "SKILL.md",
    "references/report-template.md",
    "references/seven-round-review.md",
    "agents/openai.yaml",
)
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$")
NAME_RE = re.compile(r"^[a-z0-9-]{1,64}$")
VERSION_RE = re.compile(r"(?m)^  version:\s*(\S+)\s*$")
# Sensitive-looking tracked files. .env.example is explicitly allowed.
SENSITIVE_RE = re.compile(
    r"(?:^|/)(?:\.env(?:\..+)?|id_rsa|id_dsa|id_ecdsa|.*\.(?:pem|key|p12|pfx)|secrets?\.[^/]+)$",
    re.IGNORECASE,
)
EVIDENCE_ID_RE = re.compile(r"\bE-\d{3,}\b")

PASS, FAIL, SKIP = "PASS", "FAIL", "SKIP"


class Result:
    def __init__(self) -> None:
        self.items: list[tuple[str, str]] = []

    def add(self, status: str, message: str) -> None:
        self.items.append((status, message))

    @property
    def failed(self) -> bool:
        return any(status == FAIL for status, _ in self.items)

    def render(self) -> None:
        for status, message in self.items:
            print(f"[{status}] {message}")
        n_fail = sum(s == FAIL for s, _ in self.items)
        n_skip = sum(s == SKIP for s, _ in self.items)
        n_pass = sum(s == PASS for s, _ in self.items)
        print(f"\nSummary: {n_pass} passed, {n_fail} failed, {n_skip} skipped")


def parse_frontmatter(text: str) -> dict[str, str]:
    """Parse the simple two-field frontmatter used by Agent Skills."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("missing opening '---' frontmatter delimiter")
    fields: dict[str, str] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        match = re.match(r"^([A-Za-z_][A-Za-z0-9_]*):\s*(.*)$", line)
        if match:
            fields[match.group(1)] = match.group(2).strip()
    raise ValueError("missing closing '---' frontmatter delimiter")


def check_structure(repo: Path, skill: Path, result: Result) -> None:
    manifest = skill / "SKILL.md"
    if not manifest.is_file():
        result.add(FAIL, f"missing {manifest.relative_to(repo)}")
        return

    text = manifest.read_text(encoding="utf-8", errors="replace")
    try:
        fm = parse_frontmatter(text)
    except ValueError as exc:
        result.add(FAIL, f"SKILL.md frontmatter: {exc}")
        return

    name = fm.get("name", "")
    description = fm.get("description", "")
    result.add(PASS if name and NAME_RE.match(name) else FAIL,
               f"frontmatter.name = {name!r} (lowercase/digits/hyphen, <=64)")
    result.add(PASS if description and len(description) <= 1024 else FAIL,
               f"frontmatter.description length = {len(description)} (1..1024)")
    result.add(PASS if "Use when" in description or "use when" in description else SKIP,
               "description contains a 'Use when' trigger phrase")

    version_match = VERSION_RE.search(text)
    version = version_match.group(1) if version_match else ""
    result.add(PASS if SEMVER_RE.match(version) else FAIL,
               f"metadata.version = {version!r} (SemVer)")

    for rel in REQUIRED_FILES:
        path = skill / rel
        result.add(PASS if path.is_file() else FAIL,
                   f"required file exists: {rel}")

    # Reference links in SKILL.md must resolve to real files inside the Skill.
    links = re.findall(r"\[[^\]]+\]\(([^)]+)\)", text)
    checked = 0
    for link in links:
        target = link.split("#", 1)[0].split("?", 1)[0]
        if not target or re.match(r"^[a-z]+://", target) or target.startswith("mailto:"):
            continue
        checked += 1
        resolved = (skill / target).resolve()
        inside = resolved == skill.resolve() or skill.resolve() in resolved.parents
        result.add(PASS if resolved.is_file() and inside else FAIL,
                   f"link resolves inside Skill: {target}")

    if checked == 0:
        result.add(SKIP, "no local markdown links found in SKILL.md")

    changelog = repo / "CHANGELOG.md"
    if not changelog.is_file():
        result.add(FAIL, "CHANGELOG.md is missing")
    elif not version:
        result.add(FAIL, "cannot check CHANGELOG version: no SKILL.md version")
    else:
        has_section = re.search(rf"(?m)^##\s+{re.escape(version)}(?:\s|$)",
                                changelog.read_text(encoding="utf-8", errors="replace"))
        result.add(PASS if has_section else FAIL,
                   f"CHANGELOG.md contains an exact '## {version}' section")


def check_evidence(repo: Path, skill: Path, result: Result) -> None:
    """Verify report evidence IDs resolve, and the template exposes an ID column."""
    template = skill / "references" / "report-template.md"
    if template.is_file():
        content = template.read_text(encoding="utf-8", errors="replace")
        result.add(PASS if "Evidence ID" in content else FAIL,
                   "report template declares an Evidence ID column")
        result.add(PASS if "Reachability" in content else FAIL,
                   "report template declares a Reachability column")

    report_dir = repo / "docs" / "codebase-learning"
    if not report_dir.is_dir():
        result.add(SKIP, "no generated report directory; evidence reference check skipped")
        return

    index = report_dir / "evidence-index.md"
    if not index.is_file():
        result.add(FAIL, "report directory exists but evidence-index.md is missing")
        return

    defined = set(EVIDENCE_ID_RE.findall(index.read_text(encoding="utf-8", errors="replace")))
    result.add(PASS if defined else FAIL,
               f"evidence index defines {len(defined)} evidence ID(s)")

    dangling: list[str] = []
    for doc in sorted(report_dir.rglob("*.md")):
        if doc == index:
            continue
        for eid in EVIDENCE_ID_RE.findall(doc.read_text(encoding="utf-8", errors="replace")):
            if eid not in defined:
                dangling.append(f"{doc.relative_to(repo)}:{eid}")
    if dangling:
        result.add(FAIL, "dangling evidence ID references: " + ", ".join(dangling[:8]))
    else:
        result.add(PASS, "all report evidence ID references resolve to the index")


def iter_tracked_or_present(repo: Path) -> Iterable[Path]:
    """Yield candidate files: git-tracked when available, otherwise all files."""
    try:
        proc = subprocess.run(
            ["git", "ls-files"], cwd=str(repo), capture_output=True, text=True, timeout=20
        )
        if proc.returncode == 0 and proc.stdout.strip():
            for line in proc.stdout.splitlines():
                path = repo / line
                if path.is_file():
                    yield path
            return
    except (OSError, subprocess.SubprocessError):
        pass
    for path in repo.rglob("*"):
        if path.is_file() and ".git" not in path.parts:
            yield path


def check_secrets(repo: Path, result: Result) -> None:
    hits = [str(p.relative_to(repo)) for p in iter_tracked_or_present(repo)
            if SENSITIVE_RE.search(str(p)) and p.name != ".env.example"]
    if hits:
        result.add(FAIL, "sensitive-looking files present: " + ", ".join(hits[:8]))
    else:
        result.add(PASS, "no sensitive-looking tracked files")


def check_smoke(repo: Path, skill: Path, shell: str, result: Result) -> None:
    script_name = "install.ps1" if shell == "powershell" else "install.sh"
    script = repo / "scripts" / script_name
    if not script.is_file():
        result.add(FAIL, f"smoke test cannot find {script_name}")
        return

    if shell == "powershell":
        exe = shutil.which("pwsh") or shutil.which("powershell")
        if not exe:
            result.add(SKIP, "PowerShell not available; smoke test skipped")
            return
        command = [exe, "-NoProfile", "-ExecutionPolicy", "Bypass",
                   "-File", str(script), "-Source", str(skill),
                   "-Agent", "codex", "-Scope", "Project", "-Dest"]
    else:
        exe = shutil.which("bash")
        if not exe:
            result.add(SKIP, "bash not available; smoke test skipped")
            return
        command = [exe, str(script), "--source", str(skill),
                   "--agent", "codex", "--project", "--dest"]

    tmp_root = Path(tempfile.mkdtemp(prefix="codebase-skill-smoke-"))
    try:
        dest = tmp_root / "skills"
        proc = subprocess.run(command + [str(dest)], capture_output=True,
                              text=True, timeout=120)
        result.add(PASS if proc.returncode == 0 else FAIL,
                   f"install ({shell}) exit code = {proc.returncode}")
        if proc.returncode != 0:
            result.add(FAIL, f"install stderr: {proc.stderr.strip()[:300]}")

        target = dest / "codebase-learning-analyzer"
        result.add(PASS if (target / "SKILL.md").is_file() else FAIL,
                   "installed Skill contains SKILL.md")
        residue = [p.name for p in dest.glob(".codebase-*")]
        result.add(PASS if not residue else FAIL,
                   f"no stage/backup residue after install: {residue or 'none'}")

        # Second install without --force must be rejected with a non-zero code.
        proc2 = subprocess.run(command + [str(dest)], capture_output=True,
                               text=True, timeout=120)
        result.add(PASS if proc2.returncode != 0 else FAIL,
                   f"reinstall without --force rejected (exit {proc2.returncode})")
    except subprocess.SubprocessError as exc:
        result.add(FAIL, f"smoke test execution error: {exc}")
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    default_skill = Path(__file__).resolve().parent.parent / ".agents" / "skills" / "codebase-learning-analyzer"
    parser.add_argument("--skill", type=Path, default=default_skill,
                        help="Path to the Skill package directory")
    parser.add_argument("--smoke", action="store_true",
                        help="Also run an isolated install smoke test")
    parser.add_argument("--smoke-shell", choices=("bash", "powershell"), default="bash",
                        help="Which installer to exercise with --smoke")
    args = parser.parse_args(argv)

    skill = args.skill.resolve()
    repo = skill.parent.parent.parent if skill.parts[-2:] == ("skills", "codebase-learning-analyzer") else Path.cwd().resolve()
    if not skill.is_dir():
        print(f"ERROR: Skill directory not found: {skill}", file=sys.stderr)
        return 2

    result = Result()
    print(f"Validating Skill: {skill}")
    print(f"Repository root:  {repo}\n")
    check_structure(repo, skill, result)
    check_evidence(repo, skill, result)
    check_secrets(repo, result)
    if args.smoke:
        check_smoke(repo, skill, args.smoke_shell, result)
    result.render()
    return 1 if result.failed else 0


if __name__ == "__main__":
    sys.exit(main())
