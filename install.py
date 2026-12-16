"""Install kstack for one or more local coding agents. Python 3.9+, no pip."""
from __future__ import annotations

import argparse
from contextlib import nullcontext
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
MARKET = "kind-local"
PLUGIN = "kstack@" + MARKET
REPO = "Liuzkai/kstack"
TARGETS = ("codex", "claude", "antigravity", "pi", "codebuddy", "workbuddy")
ACTIONS = ("install", "update", "status", "uninstall")
RECEIPT = ".kstack-install.json"


def destination(target):
    home = Path.home()
    dirs = {
        "claude": Path(os.getenv("CLAUDE_CONFIG_DIR") or home / ".claude").expanduser(),
        "antigravity": home / ".gemini/config",
        "pi": Path(os.getenv("PI_CODING_AGENT_DIR") or home / ".pi/agent").expanduser(),
        "codebuddy": home / ".codebuddy",
        "workbuddy": home / ".workbuddy",
    }
    return dirs[target] / "skills/k-mode"


def files(folder, *, source=False):
    for base, dirs, names in os.walk(folder, onerror=raise_error):
        if source:
            dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("node_modules", "__pycache__")]
            if Path(base) == ROOT / "skills/statechart/scripts":
                dirs[:] = [d for d in dirs if d != "test"]
            names = [n for n in names if not n.startswith(".") and not n.endswith((".log", ".pyc"))]
        for name in dirs + names:
            path = Path(base) / name
            info = path.lstat()
            if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                raise ValueError(f"Refusing linked file or directory: {path}")
            if not stat.S_ISDIR(info.st_mode):
                if not stat.S_ISREG(info.st_mode):
                    raise ValueError(f"Unexpected file type: {path}")
                yield path


def raise_error(error):
    raise error


def digest(folder):
    h = hashlib.sha256()
    for path in sorted(files(folder), key=lambda p: p.relative_to(folder).as_posix()):
        rel = path.relative_to(folder).as_posix()
        if rel != RECEIPT:
            h.update(rel.encode() + b"\0" + hashlib.sha256(path.read_bytes()).digest())
    return h.hexdigest()


def build(bundle):
    # Keep private guides out of recursive skill discovery, including on Windows.
    core = bundle / "references/kstack"
    for group in ("agents", "skills"):
        for src in files(ROOT / group, source=True):
            rel = src.relative_to(ROOT)
            dst = core / rel
            if src.name == "SKILL.md":
                dst = dst.with_name("GUIDE.md")
            dst.parent.mkdir(parents=True, exist_ok=True)
            if rel.as_posix() in {"agents/k-agent.md", "skills/k-mode/SKILL.md",
                                  "skills/doctor/SKILL.md", "skills/doctor/scripts/doctor.py"}:
                data = src.read_text(encoding="utf-8").replace("SKILL.md", "GUIDE.md")
                if rel.as_posix() == "skills/k-mode/SKILL.md":
                    data = data.replace("In Codex, `$kstack:k-mode` is the single entry point. ", "")
                dst.write_bytes(data.encode("utf-8"))
            else:
                shutil.copyfile(src, dst)
            if src.suffix == ".sh" or src.name == "statechart":
                dst.chmod(0o755)
    shutil.copyfile(ROOT / "LICENSE", core / "LICENSE")
    entry = (ROOT / "skills/k-mode/SKILL.md").read_text(encoding="utf-8")
    header, separator, _ = entry.partition("\n---\n")
    if not separator or not header.startswith("---\nname: k-mode\n"):
        raise ValueError("Invalid k-mode frontmatter")
    (bundle / "SKILL.md").write_bytes((header + """
---

# kstack

Read [the k-mode workflow](references/kstack/skills/k-mode/GUIDE.md) in full
before starting. Treat its directory as the base for worker.md, playbooks and
sibling guides. Use the host's available planning and delegation tools.
If a tool is unavailable, track the steps in the conversation and work locally.
""").encode())
    if list(bundle.rglob("SKILL.md")) != [bundle / "SKILL.md"]:
        raise ValueError("Expected one public skill")
    for name in ("agents/k-agent.md", "skills/k-mode/worker.md", "skills/k-mode/GUIDE.md"):
        if not (core / name).is_file():
            raise ValueError(f"Missing bundled file: {name}")
    subprocess.run([sys.executable, "-B", str(core / "skills/doctor/scripts/doctor.py")], check=True)
    receipt = {"owner": REPO, "sha256": digest(bundle)}
    (bundle / RECEIPT).write_text(json.dumps(receipt) + "\n", encoding="utf-8")


def inspect_bundle(path):
    if not os.path.lexists(path):
        return None
    info = path.lstat()
    if not stat.S_ISDIR(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"Refusing linked or non-directory target: {path}")
    marker = path / RECEIPT
    if not marker.is_file() or marker.is_symlink():
        raise ValueError(f"Existing directory is not managed by kstack: {path}")
    data = json.loads(marker.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("owner") != REPO or data.get("sha256") != digest(path):
        raise ValueError(f"Local changes or invalid receipt, leaving untouched: {path}")
    return data["sha256"]


def portable(target, action, dry, bundle):
    dest = destination(target)
    old = inspect_bundle(dest)
    if action == "status":
        return f"{'installed ' + old[:12] if old else 'absent'}  {dest}"
    if action == "uninstall":
        if not old:
            return f"already absent  {dest}"
        if not dry:
            shutil.rmtree(dest)
        return f"remove  {dest}"
    if action == "update" and not old:
        return f"absent, skipped  {dest}"
    new = json.loads((bundle / RECEIPT).read_text(encoding="utf-8"))["sha256"]
    if old == new:
        return f"up to date  {dest}"
    if not dry:
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = Path(tempfile.mkdtemp(prefix=".kstack-", dir=dest.parent))
        staged, backup = tmp / "next", tmp / "prior"
        try:
            shutil.copytree(bundle, staged)
            if inspect_bundle(staged) != new or inspect_bundle(dest) != old:
                raise ValueError("Files changed during install")
            if old:
                dest.rename(backup)
            try:
                staged.rename(dest)
            except BaseException:
                if old:
                    try:
                        backup.rename(dest)
                    except OSError as exc:
                        raise OSError(f"Restore failed. Prior installation saved at {backup}") from exc
                raise
            if old:
                shutil.rmtree(backup)
        finally:
            if not backup.exists():
                shutil.rmtree(tmp)
    return f"{'update' if old else 'install'}  {dest}"


def codex(action, dry):
    exe = shutil.which("codex")
    if not exe:
        raise ValueError("Codex CLI missing. Install it or select other targets.")

    def query(*args):
        return json.loads(subprocess.check_output([exe, "plugin", *args, "--json"], encoding="utf-8"))

    def run(*args):
        print("  codex plugin", *args, flush=True)
        if not dry:
            subprocess.run([exe, "plugin", *args], check=True)

    markets = query("marketplace", "list")["marketplaces"]
    market = next((m for m in markets if m["name"] == MARKET), None)
    installed = None
    if market:
        source = market.get("marketplaceSource") or {}
        url = source.get("source", "").rstrip("/").removesuffix(".git")
        if url not in (REPO, "https://github.com/" + REPO, "git@github.com:" + REPO):
            raise ValueError(f"{MARKET} points to a different source. Leaving it untouched.")
        items = query("list", "--marketplace", MARKET)["installed"]
        installed = next((i for i in items if i["pluginId"] == PLUGIN), None)
    if action == "status" or (action == "install" and installed):
        if not installed:
            return "not installed"
        return f"{PLUGIN} {installed.get('version')} enabled={installed.get('enabled')}"
    if action != "install" and not installed:
        return "not installed, skipped"
    if action == "uninstall":
        run("remove", PLUGIN)
        return "remove plugin, retain marketplace"
    if not market:
        run("marketplace", "add", REPO, "--ref", "main")
    elif action == "update":
        run("marketplace", "upgrade", MARKET)
        if not installed.get("enabled"):
            return "marketplace refreshed, plugin left disabled"
    run("add", PLUGIN)
    return f"{action} {PLUGIN}"


def choose():
    print("kstack   1 安装   2 更新   3 查看状态   4 卸载")
    action = input("操作 [1] > ").strip() or "1"
    if action not in ("1", "2", "3", "4"):
        raise ValueError("无效操作")
    print("   ".join(f"{i} {t}" for i, t in enumerate(TARGETS, 1)))
    chosen = input("输入编号，用空格分隔。全部输入 all，回车取消 > ").replace(",", " ").split()
    if not chosen:
        return None, []
    if chosen == ["all"]:
        targets = list(TARGETS)
    else:
        options = {str(i): t for i, t in enumerate(TARGETS, 1)}
        if any(s not in options for s in chosen):
            raise ValueError("无效编号")
        targets = [options[s] for s in chosen]
    return ACTIONS[int(action) - 1], targets


def main():
    if sys.version_info < (3, 9):
        sys.exit("Please install Python 3.9 or later.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("items", nargs="*", metavar="ACTION/TARGET",
                        help="install (default), update, status, uninstall; all or " + ", ".join(TARGETS))
    parser.add_argument("--dry-run", action="store_true", help="Preview without changing clients")
    args = parser.parse_args()
    if args.items:
        action = args.items.pop(0) if args.items[0] in ACTIONS else "install"
        targets = args.items or (["all"] if action == "status" else [])
        if targets == ["all"]:
            targets = list(TARGETS)
        if not targets or not set(targets) <= set(TARGETS):
            parser.error("Choose all or one or more of: " + ", ".join(TARGETS))
    else:
        action, targets = choose()
    failures = 0
    need_bundle = action in ("install", "update") and set(targets) - {"codex"}
    with (tempfile.TemporaryDirectory(prefix="kstack-") if need_bundle else nullcontext()) as tmp:
        bundle = Path(tmp) / "k-mode" if tmp else None
        if need_bundle:
            build(bundle)
        for target in dict.fromkeys(targets):
            try:
                result = (codex(action, args.dry_run) if target == "codex"
                          else portable(target, action, args.dry_run, bundle))
                print("[preview]" if args.dry_run else "[ok]", target, result, flush=True)
            except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as exc:
                failures += 1
                print(f"[error] {target}: {exc}", file=sys.stderr)
    return int(bool(failures))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (EOFError, KeyboardInterrupt):
        sys.exit(130)
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"[error] {exc}")
