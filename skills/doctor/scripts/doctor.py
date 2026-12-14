#!/usr/bin/env python3
"""Health checker for the kstack skill repository."""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import sys
from pathlib import Path
from typing import Any

# CJK Unified Ideographs, Hiragana/Katakana, Hangul, CJK symbols & fullwidth punctuation
NON_ENGLISH_RE = re.compile(
    r"[\u3000-\u303f\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uac00-\ud7af\uff00-\uffef]"
)
MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
PLAYBOOK_REF_RE = re.compile(r"playbooks/([a-z0-9-]+)\.md")
PRINCIPLE_REF_RE = re.compile(r"\bprinciple-([a-z0-9-]+)\b")


def load_config(root: Path) -> dict[str, Any]:
    cfg_path = root / "skills" / "doctor" / "config.json"
    if not cfg_path.is_file():
        return {
            "user_facing_docs": ["README.md", "CHANGELOG.md", "PRUNE_CHECKLIST.md", "docs/**"],
            "non_english_whitelist": [],
            "legacy_whitelist": ["skills/doctor/**"],
            "legacy_terms": [],
        }
    return json.loads(cfg_path.read_text(encoding="utf-8"))


def matches_any(rel_posix: str, patterns: list[str]) -> bool:
    for pat in patterns:
        if fnmatch.fnmatch(rel_posix, pat):
            return True
        if pat.endswith("/**") and rel_posix.startswith(pat[:-3] + "/"):
            return True
    return False


def parse_frontmatter(text: str) -> dict[str, str] | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        return None
    data: dict[str, str] = {}
    for line in lines[1:end_idx]:
        if ":" in line and not line.startswith(" ") and not line.startswith("\t"):
            k, v = line.split(":", 1)
            data[k.strip()] = v.strip().strip('"').strip("'")
    return data


def to_kebab(title: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9\s-]", "", title)
    return re.sub(r"\s+", "-", cleaned.strip()).lower()


def strip_code_fences(text: str) -> list[tuple[int, str]]:
    """Return (1-based line_no, line) excluding fenced code blocks."""
    out: list[tuple[int, str]] = []
    in_fence = False
    for idx, line in enumerate(text.splitlines(), 1):
        stripped = line.lstrip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append((idx, line))
    return out


def run_checks(root: Path) -> tuple[list[dict[str, Any]], dict[str, int]]:
    cfg = load_config(root)
    issues: list[dict[str, Any]] = []

    def add_issue(check: str, path: str, message: str, line: int | None = None) -> None:
        item: dict[str, Any] = {"check": check, "path": path, "message": message}
        if line is not None:
            item["line"] = line
        issues.append(item)

    skills_dir = root / "skills"
    agents_dir = root / "agents"
    kmode_skill = skills_dir / "k-mode" / "SKILL.md"
    playbooks_dir = skills_dir / "k-mode" / "playbooks"

    skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir()) if skills_dir.is_dir() else []
    agent_files = sorted(agents_dir.glob("*.md")) if agents_dir.is_dir() else []
    playbook_files = sorted(playbooks_dir.glob("*.md")) if playbooks_dir.is_dir() else []
    principle_dirs = [p for p in skill_dirs if p.name.startswith("principle-")]

    # 1. Skill frontmatter & naming
    for sdir in skill_dirs:
        sfile = sdir / "SKILL.md"
        rel = sfile.relative_to(root).as_posix()
        if not sfile.is_file():
            add_issue("frontmatter", sdir.relative_to(root).as_posix(), "Missing SKILL.md")
            continue
        fm = parse_frontmatter(sfile.read_text(encoding="utf-8"))
        if fm is None:
            add_issue("frontmatter", rel, "Missing or unclosed YAML frontmatter")
            continue
        if fm.get("name") != sdir.name:
            add_issue(
                "frontmatter",
                rel,
                f"Frontmatter name '{fm.get('name')}' does not match directory '{sdir.name}'",
            )
        if not fm.get("description"):
            add_issue("frontmatter", rel, "Frontmatter description is empty")

    # 2. Agent frontmatter & naming
    for afile in agent_files:
        rel = afile.relative_to(root).as_posix()
        fm = parse_frontmatter(afile.read_text(encoding="utf-8"))
        if fm is None:
            add_issue("frontmatter", rel, "Missing or unclosed YAML frontmatter")
            continue
        if fm.get("name") != afile.stem:
            add_issue(
                "frontmatter",
                rel,
                f"Frontmatter name '{fm.get('name')}' does not match filename '{afile.stem}'",
            )
        if not fm.get("description"):
            add_issue("frontmatter", rel, "Frontmatter description is empty")

    # 3 & 4. k-mode Playbooks & Principles index sync
    if not kmode_skill.is_file():
        add_issue("index", "skills/k-mode/SKILL.md", "Missing core k-mode/SKILL.md")
    else:
        ktext = kmode_skill.read_text(encoding="utf-8")

        # Parse ## Playbooks section
        pb_match = re.search(r"^## Playbooks\s*\n(.*?)(?=^## |\Z)", ktext, re.M | re.S)
        if not pb_match:
            add_issue("index", "skills/k-mode/SKILL.md", "Missing '## Playbooks' section")
        else:
            pb_lines = [l.strip() for l in pb_match.group(1).splitlines() if l.strip()]
            listed_raw = pb_lines[-1].rstrip(".") if pb_lines else ""
            listed_playbooks = {to_kebab(item) for item in listed_raw.split(",") if item.strip()}
            actual_playbooks = {p.stem for p in playbook_files}
            for missing in sorted(listed_playbooks - actual_playbooks):
                add_issue(
                    "playbook-sync",
                    "skills/k-mode/SKILL.md",
                    f"Listed playbook '{missing}' has no file skills/k-mode/playbooks/{missing}.md",
                )
            for orphan in sorted(actual_playbooks - listed_playbooks):
                add_issue(
                    "playbook-sync",
                    f"skills/k-mode/playbooks/{orphan}.md",
                    f"Playbook file '{orphan}.md' is not listed in skills/k-mode/SKILL.md",
                )

        # Parse ## Principles section
        pr_match = re.search(r"^## Principles\s*\n(.*?)(?=^## |\Z)", ktext, re.M | re.S)
        if not pr_match:
            add_issue("index", "skills/k-mode/SKILL.md", "Missing '## Principles' section")
        else:
            indexed_principles: set[str] = set()
            for line in pr_match.group(1).splitlines():
                m = re.match(r"^- \*\*([^*]+?)\.?\*\*", line.strip())
                if m:
                    indexed_principles.add("principle-" + to_kebab(m.group(1)))
            actual_principles = {p.name for p in principle_dirs}
            for missing in sorted(indexed_principles - actual_principles):
                add_issue(
                    "principle-sync",
                    "skills/k-mode/SKILL.md",
                    f"Indexed principle '{missing}' has no directory skills/{missing}/",
                )
            for orphan in sorted(actual_principles - indexed_principles):
                add_issue(
                    "principle-sync",
                    f"skills/{orphan}/SKILL.md",
                    f"Principle directory '{orphan}' is not indexed in skills/k-mode/SKILL.md",
                )

    # Collect all Markdown files under skills/ and agents/
    md_files: list[Path] = []
    for base in (skills_dir, agents_dir):
        if base.is_dir():
            md_files.extend(sorted(base.rglob("*.md")))

    actual_playbook_names = {p.stem for p in playbook_files}
    actual_principle_names = {p.name for p in principle_dirs}
    legacy_terms: list[str] = cfg.get("legacy_terms", [])
    legacy_whitelist: list[str] = cfg.get("legacy_whitelist", [])
    user_facing_docs: list[str] = cfg.get("user_facing_docs", [])
    non_english_whitelist: list[str] = cfg.get("non_english_whitelist", [])

    for mfile in md_files:
        rel = mfile.relative_to(root).as_posix()
        text = mfile.read_text(encoding="utf-8")
        lines_no_fence = strip_code_fences(text)

        # 5. Relative markdown links, playbook refs, principle refs
        for ln, line in lines_no_fence:
            for link_m in MD_LINK_RE.finditer(line):
                target = link_m.group(1)
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                target_clean = target.split("#", 1)[0]
                if not target_clean:
                    continue
                resolved = (mfile.parent / target_clean).resolve()
                if not resolved.exists():
                    add_issue("broken-link", rel, f"Broken relative link '{target}'", ln)

            for pb_m in PLAYBOOK_REF_RE.finditer(line):
                pb_name = pb_m.group(1)
                if pb_name not in actual_playbook_names and "<" not in pb_name:
                    add_issue(
                        "broken-ref",
                        rel,
                        f"Referenced playbook 'playbooks/{pb_name}.md' does not exist",
                        ln,
                    )

            for pr_m in PRINCIPLE_REF_RE.finditer(line):
                pr_name = "principle-" + pr_m.group(1)
                if pr_name == "principle-title":
                    continue
                if pr_name not in actual_principle_names:
                    add_issue(
                        "broken-ref",
                        rel,
                        f"Referenced principle '{pr_name}' does not exist",
                        ln,
                    )

        # 6. Legacy / host-coupling terms
        if not matches_any(rel, legacy_whitelist):
            for ln, line in enumerate(text.splitlines(), 1):
                for term in legacy_terms:
                    if term in line:
                        add_issue("legacy-leak", rel, f"Forbidden legacy/host term '{term}'", ln)

        # 7. English-only policy (with whitelist)
        if not matches_any(rel, user_facing_docs) and not matches_any(rel, non_english_whitelist):
            for ln, line in enumerate(text.splitlines(), 1):
                if NON_ENGLISH_RE.search(line):
                    snippet = line.strip()[:80]
                    add_issue(
                        "language",
                        rel,
                        f"Non-English text detected (add to skills/doctor/config.json non_english_whitelist if intentional): {snippet}",
                        ln,
                    )

    stats = {
        "skills": len(skill_dirs),
        "playbooks": len(playbook_files),
        "principles": len(principle_dirs),
        "agents": len(agent_files),
        "md_files_scanned": len(md_files),
        "issues": len(issues),
    }
    return issues, stats


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate kstack skill library health.")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[3],
        help="Path to the kstack repository root (default: auto-detected).",
    )
    parser.add_argument("--json", action="store_true", help="Print JSON output.")
    args = parser.parse_args()

    root = args.root.resolve()
    issues, stats = run_checks(root)

    if args.json:
        print(json.dumps({"ok": len(issues) == 0, "root": str(root), "stats": stats, "issues": issues}, indent=2, ensure_ascii=False))
    else:
        status = "PASS" if not issues else "FAIL"
        print(
            f"[kstack doctor] {status} | skills={stats['skills']} "
            f"(principles={stats['principles']}) playbooks={stats['playbooks']} "
            f"agents={stats['agents']} scanned={stats['md_files_scanned']} issues={stats['issues']}"
        )
        for item in issues:
            loc = f"{item['path']}:{item['line']}" if "line" in item else item["path"]
            print(f"  - [{item['check']}] {loc}: {item['message']}")

    return 0 if not issues else 1


if __name__ == "__main__":
    sys.exit(main())
