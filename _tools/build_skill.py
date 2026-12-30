#!/usr/bin/env python3
"""Build the bid-intake skill from this workspace, so its rules have one home. Standard library only.

    python _tools/build_skill.py                          write _skills/dist/bid-intake.zip, to upload
    python _tools/build_skill.py --install claude codex   also install on this computer

claude: ~/.claude/skills. codex: ~/.agents/skills, which Gemini CLI reads too. An installed copy remembers
where this workspace is and uses it; an uploaded one carries a copy of the rules. bids/ is never included.
Rerun after changing a rule, contract or template.
"""
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
import bid

ROOT = Path(__file__).resolve().parent.parent
NAME = "bid-intake"
PARTS = ("AGENTS.md", "CLAUDE.md", "GEMINI.md", "CONTEXT.md", ".gitignore", "_shared", "_templates", "_tools", "setup", "stages")
HOMES = {"claude": ".claude/skills", "codex": ".agents/skills"}


def build(to):
    shutil.copytree(ROOT / "_skills" / NAME, to, ignore=shutil.ignore_patterns("__pycache__", "assets"))
    ws = to / "assets" / "workspace"
    ws.mkdir(parents=True)
    for part in PARTS:
        src = ROOT / part
        if src.is_dir():
            shutil.copytree(src, ws / part, ignore=shutil.ignore_patterns("__pycache__", "build_skill.py"))
        else:
            shutil.copy2(src, ws / part)
    entry = (ws / "AGENTS.md").read_text(encoding="utf-8").splitlines(True)
    (ws / "AGENTS.md").write_text("".join(x for x in entry if not x.startswith("| `_skills/`")), encoding="utf-8", newline="\n")
    steps = (ws / "CONTEXT.md").read_text(encoding="utf-8").splitlines(True)
    (ws / "CONTEXT.md").write_text("".join(x for x in steps if "build_skill.py" not in x).replace("\n4. Commit.", "\n3. Commit."), encoding="utf-8", newline="\n")
    (ws / "_tools" / "VERSION").write_text(f"skill copy of {bid.version()}\n", encoding="utf-8")
    front = (to / "SKILL.md").read_text(encoding="utf-8").split("---")[1]
    about = re.search(r"^description: (.+)$", front, re.M)[1]
    if f"\nname: {NAME}\n" not in front or len(about) > 1024 or ": " in about or "<" in about:
        sys.exit("SKILL.md: name must match the folder; description at most 1024 characters, without ': ' or '<'")


def main():
    args = sys.argv[1:]
    homes = args[1:] if args[:1] == ["--install"] else []
    if (args and not homes) or any(h not in HOMES for h in homes):
        sys.exit(__doc__)
    with tempfile.TemporaryDirectory() as tmp:
        made = Path(tmp) / NAME
        build(made)
        out = ROOT / "_skills" / "dist" / f"{NAME}.zip"
        out.parent.mkdir(exist_ok=True)
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(p for p in made.rglob("*") if p.is_file()):
                z.write(f, f.relative_to(made.parent).as_posix())
        print(f"wrote {out.relative_to(ROOT).as_posix()}: {out.stat().st_size // 1024} KB, {bid.version()}")
        for h in homes:
            to = Path.home() / HOMES[h] / NAME
            if to.exists():
                mark = to / "SKILL.md"
                if not mark.is_file() or f"name: {NAME}\n" not in mark.read_text(encoding="utf-8"):
                    sys.exit(f"{to} is something else; not replaced")
                shutil.rmtree(to)
            shutil.copytree(made, to)
            (to / "workspace-path.txt").write_text(str(ROOT) + "\n", encoding="utf-8")
            print(f"installed for {h}: {to}")


if __name__ == "__main__":
    main()
