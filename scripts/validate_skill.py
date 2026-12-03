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
from pathlib import Path, PureWindowsPath
from typing import Iterable
from urllib.parse import unquote

SKILL_NAME = "codebase-learning-analyzer"
REQUIRED_FILES = (
    "SKILL.md",
    "references/report-template.md",
    "references/seven-round-review.md",
    "agents/openai.yaml",
)
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$")
# Sensitive-looking tracked files. .env.example is explicitly allowed.
SENSITIVE_RE = re.compile(
    r"(?:^|/)(?:\.env(?:\..+)?|id_rsa|id_dsa|id_ecdsa|.*\.(?:pem|key|p12|pfx)|secrets?\.[^/]+)$",
    re.IGNORECASE,
)
EVIDENCE_ID = r"E-[0-9]{3,}"
EVIDENCE_ID_RE = re.compile(rf"\b{EVIDENCE_ID}\b")
EVIDENCE_ROW_RE = re.compile(rf"^\s*\|?\s*(`?)({EVIDENCE_ID})\1\s*\|")
ANCHOR_LINE_RE = re.compile(r"L([1-9][0-9]*)(?:-L([1-9][0-9]*))?")
TABLE_DIVIDER_RE = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)+\|?\s*$")
FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
LINK_RE = re.compile(r'''\[[^\]]+\]\(\s*(?:<([^>]+)>|([^\s)]+))(?:\s+(?:"[^"]*"|'[^']*'))?\s*\)''')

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
    """Read the inline manifest fields used by this package."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("missing opening '---' frontmatter delimiter")
    fields: dict[str, str] = {}
    section = ""
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        match = re.match(r"^([A-Za-z_][A-Za-z0-9_]*):\s*(.*)$", line)
        if match:
            section, value = match.groups()
            value = value.strip()
            if section == "description" and re.fullmatch(r"[|>][1-9+-]{0,2}", value):
                raise ValueError("description must be an inline scalar in this package")
            fields[section] = value
        elif section == "metadata":
            match = re.fullmatch(r"  version:\s*(\S+)\s*", line)
            if match:
                fields["metadata.version"] = match.group(1)
    raise ValueError("missing closing '---' frontmatter delimiter")


def unfenced_lines(text: str) -> Iterable[tuple[int, str]]:
    """Preserve line numbers and table boundaries while ignoring fenced examples."""
    marker = ""
    for line_no, line in enumerate(text.splitlines(), 1):
        match = FENCE_RE.match(line)
        if marker:
            if match and match[1].startswith(marker) and not match[2].strip():
                marker = ""
        elif match:
            marker = match[1]
        else:
            yield line_no, line
            continue
        yield line_no, ""


def is_packaged_file(skill: Path, path: Path) -> bool:
    try:
        resolved = path.resolve()
        return skill in resolved.parents and resolved.is_file()
    except (OSError, RuntimeError, ValueError):
        return False


def check_links(skill: Path, result: Result) -> None:
    checked = 0
    documents = [skill / "SKILL.md", *sorted((skill / "references").rglob("*.md"))]
    for document in documents:
        if not is_packaged_file(skill, document):
            result.add(FAIL, f"Markdown file must resolve inside Skill: {document.relative_to(skill).as_posix()}")
            continue
        for line_no, line in unfenced_lines(document.read_text(encoding="utf-8", errors="replace")):
            for angle_target, bare_target in LINK_RE.findall(line):
                link = angle_target or bare_target
                if re.match(r"^(?:https?://|mailto:|//)", link, re.IGNORECASE):
                    continue
                target = unquote(re.split(r"[#?]", link, maxsplit=1)[0])
                if not target:
                    continue
                checked += 1
                valid = (
                    not Path(target).is_absolute()
                    and not PureWindowsPath(target).anchor
                    and is_packaged_file(skill, document.parent / target)
                )
                position = f"{document.relative_to(skill).as_posix()}:{line_no}"
                result.add(PASS if valid else FAIL, f"link resolves inside Skill: {position} -> {target}")
    if checked == 0:
        result.add(SKIP, "no local Markdown links found in Skill instructions or references")


def check_structure(repo: Path, skill: Path, result: Result) -> None:
    manifest = skill / "SKILL.md"
    if not is_packaged_file(skill, manifest):
        result.add(FAIL, f"missing or outside Skill: {manifest}")
        return

    text = manifest.read_text(encoding="utf-8", errors="replace")
    try:
        fm = parse_frontmatter(text)
    except ValueError as exc:
        result.add(FAIL, f"SKILL.md frontmatter: {exc}")
        return

    name = fm.get("name", "")
    description = fm.get("description", "")
    result.add(PASS if name == SKILL_NAME else FAIL,
               f"frontmatter.name = {name!r} (expected {SKILL_NAME!r})")
    result.add(PASS if description and len(description) <= 1024 else FAIL,
               f"frontmatter.description length = {len(description)} (1..1024)")
    result.add(PASS if "Use when" in description or "use when" in description else SKIP,
               "description contains a 'Use when' trigger phrase")

    version = fm.get("metadata.version", "")
    result.add(PASS if SEMVER_RE.match(version) else FAIL,
               f"metadata.version = {version!r} (SemVer)")

    for rel in REQUIRED_FILES:
        path = skill / rel
        result.add(PASS if is_packaged_file(skill, path) else FAIL,
                   f"required file exists: {rel}")

    check_links(skill, result)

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


def table_cells(line: str) -> list[str]:
    return [cell.strip().strip("`") for cell in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def check_anchor(anchor: str, root: Path) -> str | None:
    """Return the reason a literal evidence anchor cannot be verified."""
    raw_path, fragment, raw_lines = anchor.partition("#")
    path = PureWindowsPath(raw_path)
    if not raw_path or path.anchor or ".." in path.parts or ":" in raw_path or "\\" in raw_path:
        return "expected a repository-relative file path"
    line_range = ANCHOR_LINE_RE.fullmatch(raw_lines) if fragment else None
    if fragment and not line_range:
        return "expected #Lx or #Lx-Ly"

    try:
        source = (root / raw_path).resolve()
        relative = source.relative_to(root)
    except (OSError, ValueError, RuntimeError):
        return "path cannot be resolved inside the source checkout"
    if SENSITIVE_RE.search(relative.as_posix()) and source.name != ".env.example":
        return "sensitive-looking source path"
    if not source.is_file():
        return "source file does not exist in the selected checkout"
    if not line_range:
        return None

    try:
        first = int(line_range[1])
        last = int(line_range[2] or line_range[1])
    except ValueError:
        return "invalid line number"
    if last < first:
        return "line range ends before it starts"
    try:
        with source.open(encoding="utf-8", errors="replace") as lines:
            if any(number == last for number, _ in enumerate(lines, 1)):
                return None
    except OSError:
        return "source file cannot be read"
    return "line range exceeds the source file"


def check_evidence(
    report_dir: Path, skill: Path, result: Result, *,
    required: bool = False, source_root: Path | None = None,
) -> None:
    """Verify evidence IDs and, when available, their source anchors."""
    template = skill / "references" / "report-template.md"
    if is_packaged_file(skill, template):
        content = template.read_text(encoding="utf-8", errors="replace")
        result.add(PASS if "Evidence ID" in content else FAIL,
                   "report template declares an Evidence ID column")
        result.add(PASS if "Reachability" in content else FAIL,
                   "report template declares a Reachability column")

    if not report_dir.is_dir():
        if required or report_dir.exists():
            result.add(FAIL, f"report directory not found: {report_dir}")
        else:
            result.add(SKIP, "no generated report directory; evidence reference check skipped")
        return

    index = report_dir / "evidence-index.md"
    if not index.is_file():
        result.add(FAIL, "report directory exists but evidence-index.md is missing")
        return

    defined: dict[str, int] = {}
    duplicates: list[str] = []
    anchor_errors: list[str] = []
    checked_anchors = 0
    unchecked_rows = 0
    in_table = False
    anchor_column = None
    previous = ""
    for line_no, line in unfenced_lines(index.read_text(encoding="utf-8", errors="replace")):
        if TABLE_DIVIDER_RE.fullmatch(line):
            headers = [" ".join(cell.casefold().split()) for cell in table_cells(previous)]
            in_table = len(headers) > 1 and headers[0] in {"id", "evidence id", "证据 id", "证据id", "证据编号"}
            anchor_column = next(
                (i for i, label in enumerate(headers) if label in {"evidence anchor", "anchor", "证据锚点"}),
                None,
            )
        elif "|" not in line:
            in_table = False
        elif in_table and (match := EVIDENCE_ROW_RE.match(line)):
            evidence_id = match[2]
            if evidence_id in defined:
                duplicates.append(f"{evidence_id} (lines {defined[evidence_id]} and {line_no})")
            else:
                defined[evidence_id] = line_no
            if source_root is not None and anchor_column is not None:
                cells = table_cells(line)
                anchor = cells[anchor_column] if len(cells) > anchor_column else ""
                reason = check_anchor(anchor, source_root)
                checked_anchors += 1
                if reason:
                    anchor_errors.append(f"evidence-index.md:{line_no} ({evidence_id}): {reason}")
            else:
                unchecked_rows += 1
        previous = line
    result.add(PASS if defined else FAIL,
               f"evidence index defines {len(defined)} evidence ID(s)")
    if duplicates:
        result.add(FAIL, "duplicate evidence IDs in evidence-index.md: " + ", ".join(duplicates[:8]))
    if anchor_errors:
        result.add(FAIL, "invalid source evidence anchors: " + ", ".join(anchor_errors[:8]))
    elif checked_anchors:
        result.add(PASS, f"verified {checked_anchors} source evidence anchor(s)")
    if unchecked_rows:
        result.add(SKIP, f"{unchecked_rows} evidence row(s) without a source root or anchor column")

    dangling: list[str] = []
    for doc in sorted(report_dir.rglob("*.md")):
        if doc == index:
            continue
        for line_no, line in unfenced_lines(doc.read_text(encoding="utf-8", errors="replace")):
            for eid in EVIDENCE_ID_RE.findall(line):
                if eid not in defined:
                    dangling.append(f"{doc.relative_to(report_dir).as_posix()}:{line_no} ({eid})")
    if dangling:
        result.add(FAIL, "dangling evidence ID references: " + ", ".join(dangling[:8]))
    else:
        result.add(PASS, "all report evidence ID references resolve to the index")


def iter_tracked_or_present(repo: Path) -> Iterable[Path]:
    """Yield candidate files: git-tracked when available, otherwise all files."""
    try:
        proc = subprocess.run(
            ["git", "ls-files", "-z", "--"], cwd=repo, capture_output=True, timeout=20
        )
        if proc.returncode == 0:
            for name in proc.stdout.split(b"\0"):
                if name:
                    yield Path(os.fsdecode(name))
            return
    except (OSError, subprocess.SubprocessError):
        pass
    for path in repo.rglob("*"):
        if path.is_file() and ".git" not in path.parts:
            yield path.relative_to(repo)


def check_secrets(repo: Path, result: Result) -> None:
    hits: list[str] = []
    for path in iter_tracked_or_present(repo):
        name = path.as_posix()
        if path.name != ".env.example" and SENSITIVE_RE.search(name):
            hits.append(name)
    if hits:
        result.add(FAIL, "sensitive-looking files present: " + ", ".join(hits[:8]))
    else:
        result.add(PASS, "no sensitive-looking filenames found")


def find_bash() -> str | None:
    bash = shutil.which("bash")
    if os.name != "nt":
        return bash
    if bash:
        system_root = Path(os.environ.get("SystemRoot", r"C:\Windows")).resolve()
        if system_root not in Path(bash).resolve().parents:
            return bash
    # The system Bash launcher targets WSL, which uses a different path namespace.
    git = shutil.which("git")
    if git:
        git_bash = Path(git).resolve().parent.parent / "bin" / "bash.exe"
        if git_bash.is_file():
            return str(git_bash)
    return None


def check_smoke(repo: Path, skill: Path, shell: str, result: Result) -> None:
    script_name = "install.ps1" if shell == "powershell" else "install.sh"
    script = repo / "scripts" / script_name
    if not script.is_file():
        result.add(FAIL, f"smoke test cannot find {script_name}")
        return

    if shell == "powershell":
        exe = shutil.which("pwsh") or shutil.which("powershell")
        if not exe:
            result.add(FAIL, "PowerShell not available for the requested smoke test")
            return
        command = [exe, "-NoProfile", "-ExecutionPolicy", "Bypass",
                   "-File", str(script), "-Source", str(skill),
                   "-Agent", "codex", "-Scope", "Project", "-Dest"]
    else:
        exe = find_bash()
        if not exe:
            result.add(FAIL, "bash not available for the requested smoke test")
            return
        command = [exe, script.as_posix(), "--source", skill.as_posix(),
                   "--agent", "codex", "--project", "--dest"]

    env = os.environ.copy()
    env.pop("CODEBASE_LEARNING_REPO_URL", None)

    def package_files(root: Path) -> dict[Path, bytes]:
        root = root.resolve()
        return {
            path.relative_to(root): path.read_bytes()
            for path in root.rglob("*")
            if is_packaged_file(root, path)
        }

    try:
        expected_files = package_files(skill)
        with tempfile.TemporaryDirectory(prefix="codebase-skill-smoke-") as tmp:
            dest = Path(tmp) / "nested project" / "skills"
            command.append(str(dest) if shell == "powershell" else dest.as_posix())
            proc = subprocess.run(command, capture_output=True, env=env, timeout=120)
            result.add(PASS if proc.returncode == 0 else FAIL,
                       f"install ({shell}) into a nested destination: exit {proc.returncode}")
            if proc.returncode != 0:
                diagnostics = (proc.stderr or proc.stdout).decode("utf-8", errors="backslashreplace")
                result.add(FAIL, f"install output: {diagnostics.strip()[:300]}")
                return

            target = dest / SKILL_NAME
            installed = package_files(target) == expected_files
            result.add(PASS if installed else FAIL, "installed Skill files match the source package")
            if not installed:
                return
            residue = list(dest.glob(".codebase-*"))
            result.add(PASS if not residue else FAIL, "first install leaves no stage or backup")

            marker = target / ".smoke-local-change"
            old_content = b"previous installation"
            marker.write_bytes(old_content)
            repeated = subprocess.run(command, capture_output=True, env=env, timeout=120)
            unchanged = package_files(target) == {**expected_files, Path(marker.name): old_content}
            collision = b"Skill already exists" in repeated.stdout + repeated.stderr
            rejected = repeated.returncode == 1 and collision and unchanged and not list(dest.glob(".codebase-*"))
            result.add(PASS if rejected else FAIL,
                       f"reinstall without force reports an existing Skill and preserves the target (exit {repeated.returncode})")

            force = "-Force" if shell == "powershell" else "--force"
            upgraded = subprocess.run(command + [force], capture_output=True, env=env, timeout=120)
            backups = list(dest.glob(".codebase-backup*"))
            preserved = False
            if len(backups) == 1:
                backup_marker = backups[0] / marker.name
                preserved = backup_marker.is_file() and backup_marker.read_bytes() == old_content
            replaced = package_files(target) == expected_files
            residue = [path for path in dest.glob(".codebase-*") if path not in backups]
            passed = upgraded.returncode == 0 and replaced and preserved and not residue
            result.add(PASS if passed else FAIL,
                       f"forced upgrade replaces the target, preserves its backup and clears the stage and lock (exit {upgraded.returncode})")
    except (OSError, subprocess.SubprocessError) as exc:
        result.add(FAIL, f"smoke test execution error: {exc}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    default_skill = Path(__file__).resolve().parent.parent / ".agents" / "skills" / SKILL_NAME
    parser.add_argument("--skill", type=Path, default=default_skill,
                        help="Path to the Skill package directory")
    parser.add_argument("--report-dir", type=Path,
                        help="Validate this generated report directory instead of docs/codebase-learning")
    parser.add_argument("--source-root", type=Path,
                        help="Source checkout to validate evidence against (default: this repository)")
    parser.add_argument("--smoke", action="store_true",
                        help="Also run an isolated install smoke test")
    parser.add_argument("--smoke-shell", choices=("bash", "powershell"), default="bash",
                        help="Which installer to exercise with --smoke")
    args = parser.parse_args(argv)

    skill = args.skill.resolve()
    repo = skill.parents[2] if skill.parts[-3:] == (".agents", "skills", SKILL_NAME) else Path.cwd().resolve()
    if not skill.is_dir():
        print(f"ERROR: Skill directory not found: {skill}", file=sys.stderr)
        return 2

    result = Result()
    print(f"Validating Skill: {skill}")
    print(f"Repository root:  {repo}\n")
    check_structure(repo, skill, result)
    report_dir = args.report_dir.resolve() if args.report_dir else repo / "docs" / "codebase-learning"
    source_root = args.source_root.resolve() if args.source_root else repo
    if not source_root.is_dir():
        parser.error(f"source checkout is not a directory: {source_root}")
    check_evidence(report_dir, skill, result, required=args.report_dir is not None, source_root=source_root)
    check_secrets(repo, result)
    if args.smoke:
        check_smoke(repo, skill, args.smoke_shell, result)
    result.render()
    return 1 if result.failed else 0


if __name__ == "__main__":
    sys.exit(main())
