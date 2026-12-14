---
name: doctor
description: "Run structural, cross-reference, host-coupling, and English-only health checks across the kstack skill repository. Supports a configurable language whitelist for skills that intentionally require non-English text. Use for /doctor or after adding, renaming, or editing skills."
disable-model-invocation: true
---

# Doctor

Audit the `kstack` repository to verify every skill, playbook, principle, and agent file is structurally sound, internally consistent, free of legacy host coupling, and compliant with the English-only skill policy.

## Run

Run the headless validator from the repository root:

```sh
python skills/doctor/scripts/doctor.py
```

Pass `--json` for machine-readable output, or `--root <path>` to inspect another checkout. Exit code `0` means healthy; exit code `1` means one or more checks failed.

## What it checks

1. **Skill frontmatter and layout.** Every directory under `skills/` has a `SKILL.md` with valid YAML frontmatter, a `name` matching its directory name, and a non-empty `description`.
2. **Agent frontmatter and layout.** Every Markdown file under `agents/` has valid YAML frontmatter, a `name` matching its filename stem, and a non-empty `description`.
3. **Playbook index sync.** The `## Playbooks` list in `skills/k-mode/SKILL.md` matches the exact set of `skills/k-mode/playbooks/*.md` files (no missing entries, no orphan files).
4. **Principle index sync.** The `## Principles` entries in `skills/k-mode/SKILL.md` match the exact set of `skills/principle-*/` directories.
5. **Cross-references and relative links.** Every relative Markdown link, `playbooks/<name>.md` reference, and `principle-<name>` reference resolves to an existing path.
6. **Legacy and host-coupling leaks.** Flags leftover `pstack`, `poteto-mode`, `poteto-agent`, Cursor-only paths (`.cursor/`, `pstack-models.mdc`, `cursor-team-kit`), or references to deleted skills and playbooks.
7. **English-only skill policy.** All files under `skills/` and `agents/` must be written in English. User-facing docs (`README.md`, `CHANGELOG.md`, `PRUNE_CHECKLIST.md`, `docs/**`) are exempt.

## Language whitelist

Some skills legitimately require non-English text (for example, a Chinese writing or style skill). Add matching repository-relative glob patterns to `non_english_whitelist` in `skills/doctor/config.json`:

```json
{
  "non_english_whitelist": [
    "skills/chinese-writing/**"
  ]
}
```

Keep whitelist entries as narrow as possible (one skill directory or specific file, never `skills/**`).

## Fix workflow

1. Run `python skills/doctor/scripts/doctor.py`.
2. Fix each reported error at its source (rename mismatched frontmatter, update `skills/k-mode/SKILL.md` indexes, repair broken links, translate accidental non-English prose or whitelist intentional ones).
3. Re-run `doctor.py` and confirm exit code `0` before committing.

**Reply:** pass/fail verdict, error count, each fix applied (if any), and the verbatim final `doctor.py` summary output.
