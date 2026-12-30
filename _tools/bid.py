#!/usr/bin/env python3
"""Create, check and report on bids. Standard library only.

    python _tools/bid.py new BID                 create bids/BID from the template
    python _tools/bid.py status [BID]            stage progress, read from disk
    python _tools/bid.py qualify BID             stage 02 check: every criterion judged, with evidence
    python _tools/bid.py assemble BID            stage 08: join the sections into response.md
    python _tools/bid.py coverage BID STAGE      requirement coverage for 07_draft or 08_full-response
    python _tools/bid.py freeze BID [--verify]   stage 10: fingerprint the pack, or verify it
    python _tools/bid.py brief BID STAGE         check a stage's action brief and print it
    python _tools/bid.py contracts               every stage input is made by an earlier stage; context size

qualify and coverage (08 only) write check.md. Exit code 1 means a check failed.
qualify also files an earlier OR1 Clarify, so OR1 is due again. assemble reopens 09 and 10 if the
response text changed after they passed.
"""
import datetime
import hashlib
import re
import shutil
import subprocess
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
BIDS = ROOT / "bids"
STAGES = sorted(d.name for d in (ROOT / "stages").iterdir() if d.is_dir())
COMMENT = re.compile(r"<!--.*?-->", re.S)
HEADING = "Buyer's heading"
REQ = re.compile(r"\bR-\d+\b")
MONEY = re.compile(r"[€£$]\s?\d|\b(?:EUR|GBP|USD|RON|CHF)\s?\d|\d\s?(?:€|£|\$|EUR|GBP|USD|RON|CHF)(?!\w)", re.I)


def read(path):
    if not path.is_file():
        sys.exit(f"missing: {path.relative_to(ROOT).as_posix()}")
    return path.read_text(encoding="utf-8-sig")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip("\n") + "\n", encoding="utf-8", newline="\n")
    print("wrote", path.relative_to(ROOT).as_posix())


def table(path, need):
    """Rows, as dicts, of the first Markdown table whose header has the column `need`."""
    head, rows = None, []
    for line in read(path).splitlines():
        if not line.lstrip().startswith("|"):
            if head:
                break
            continue
        cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
        if head is None:
            head = cells if need in cells else None
        elif not all(re.fullmatch(r":?-+:?", c) for c in cells):
            if len(cells) != len(head):
                sys.exit(f"{path.name}: row has {len(cells)} cells, header has {len(head)}: {line.strip()[:80]}")
            rows.append(dict(zip(head, cells)))
    if head is None:
        sys.exit(f"{path.name}: no table with a '{need}' column")
    return rows


def body(text):
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            return text[end + 4:].lstrip("\n")
    return text


def find(bid):
    folder = BIDS / bid
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", bid) or not folder.is_dir():
        sys.exit(f"no such bid: {bid}")
    return folder


def verdict(folder, stage, problems, extra=""):
    today = datetime.date.today().isoformat()
    first = "pass" if not problems else f"fail: {len(problems)} problem(s), listed below"
    lines = [first, ""] + ([extra] if extra else []) + [f"- Stage: {stage}", "- Checked by: _tools/bid.py", f"- Date: {today}"]
    write(folder / stage / "check.md", "\n".join(lines + [f"- Problem: {p}" for p in problems]))
    for p in problems:
        print("  -", p)
    print(first)
    sys.exit(1 if problems else 0)


def index():
    subprocess.run([sys.executable, "-I", str(ROOT / "_tools" / "index.py"), str(BIDS)], check=False)


def version():
    """Last commit that touched this workspace, not the whole repository; -dirty if it has changed since."""
    stamp = ROOT / "_tools" / "VERSION"  # only in a copy unpacked from the skill
    if stamp.is_file():
        return stamp.read_text(encoding="utf-8").strip()

    def git(*args):
        return subprocess.run(["git", *args, "--", "."], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    try:
        commit = git("log", "-1", "--format=%h")
        return (commit + ("-dirty" if git("status", "--porcelain") else "")) if commit else "not committed"
    except OSError:
        return "not in Git"


def new(bid):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", bid):
        sys.exit("use lowercase letters, digits and hyphens, e.g. 2027-01-buyer-topic")
    folder = BIDS / bid
    if folder.exists():
        sys.exit(f"bids/{bid} already exists")
    text = read(ROOT / "_templates" / "bid-record.md")
    text = text.replace("{bid}", bid).replace("{version}", version()).replace("{date}", datetime.date.today().isoformat())
    write(folder / "CONTEXT.md", text)
    (folder / "00_buyer-pack").mkdir()
    index()
    print(f"next: put the buyer's files in bids/{bid}/00_buyer-pack/, then run stages/01_intake/CONTEXT.md")


def first_line(path):
    text = path.read_text(encoding="utf-8-sig").strip() if path.is_file() else ""
    return text.splitlines()[0].strip() if text else ""


def passed(line):
    return re.match(r"pass\b", line) is not None


def reopen(folder, stages, why):
    """Turn a passed check into a fail, keeping what the person wrote below it."""
    for stage in stages:
        path = folder / stage / "check.md"
        if passed(first_line(path)):
            write(path, f"fail: {why}\n\nEarlier check, no longer valid:\n\n" + path.read_text(encoding="utf-8-sig").strip())
            print(f"{stage} is reopened: {why}")


def file_clarify(folder):
    """Keep an answered Clarify beside the next OR1 decision."""
    here = folder / "04_or1-decision"
    if re.match(r"fail:\s*clarify\b", first_line(here / "check.md"), re.I):
        n = len(list(here.glob("check-clarify-*.md"))) + 1
        (here / "check.md").rename(here / f"check-clarify-{n}.md")
        print(f"filed the Clarify decision as 04_or1-decision/check-clarify-{n}.md: OR1 is due again")


def status(bid=None):
    BIDS.mkdir(exist_ok=True)
    folders = [find(bid)] if bid else sorted(d for d in BIDS.iterdir() if (d / "CONTEXT.md").is_file())
    if not folders:
        print("no bids yet")
    for folder in folders:
        m = re.search(r"^status:\s*([\w-]+)", read(folder / "CONTEXT.md"), re.M)
        life = m.group(1) if m else "unknown"
        print(f"\n{folder.name} [{life}]")
        skip_rom = "Next stage: 04" in ((folder / "02_qualification" / "check.md").read_text(encoding="utf-8-sig")
                                        if (folder / "02_qualification" / "check.md").is_file() else "")
        following = None
        for stage in STAGES:
            here = folder / stage
            made = here.is_dir() and any(p.is_file() and p.name != "check.md" for p in here.rglob("*"))
            line = first_line(here / "check.md")
            if stage == "03_rom" and skip_rom:
                print(f"  {stage:<18} skipped: a mandatory filter failed or is unknown")
                continue
            state = line or ("made, waiting for its check" if made else "not started")
            if following is None and not passed(line):
                following = stage
            print(f"  {stage:<18} {state}")
        if life in ("no-bid", "lost", "won", "withdrawn"):
            print("  closed")
        elif life == "shortlisted":
            print("  shortlisted: continue in OR3, outside this workspace")
        elif following == "04_or1-decision" and re.match(r"fail:\s*no bid\b", first_line(folder / following / "check.md"), re.I):
            print("  next: set the record's status to no-bid and complete Outcome")
        elif following == "04_or1-decision" and "clarify" in first_line(folder / following / "check.md").lower():
            print("  next: answer the question, then rerun 02_qualification")
        elif following:
            print(f"  next: {following}")
            waiting = folder / following / "brief.md"
            if bid and waiting.is_file() and not re.match(r"(pass|fail)\b", first_line(folder / following / "check.md")):
                print("\n" + read(waiting).strip())
        elif not (folder / "10_submission" / "receipt.md").is_file():
            print("  next: send the pack and save receipt.md")
        else:
            print("  submitted: when the buyer replies, record the outcome")
    index()


def qualify(bid):
    folder = find(bid)
    rules = table(ROOT / "stages/02_qualification/references/qualification-criteria.md", "Criterion")
    rows = table(folder / "02_qualification/qualification.md", "Verdict")
    got, problems, stops = {}, [], []
    for r in rows:
        if r["ID"] in got:
            problems.append(f"{r['ID']} appears twice")
        got[r["ID"]] = r
    for rule in rules:
        r = got.pop(rule["ID"], None)
        name = f"{rule['ID']} {rule['Criterion']}"
        if r is None:
            problems.append(f"{name}: no row")
            continue
        v = r["Verdict"]
        if v not in ("Pass", "Fail", "Unknown"):
            problems.append(f"{name}: verdict must be Pass, Fail or Unknown, not '{v}'")
        if v in ("Pass", "Fail") and "TO AGREE" in rule["Rule for Pass"]:
            problems.append(f"{name}: the rule is not agreed yet, so the verdict must be Unknown")
        if v in ("Pass", "Fail") and not r["Evidence and source"]:
            problems.append(f"{name}: {v} without evidence")
        if not r["Reason"]:
            problems.append(f"{name}: no reason")
        if rule["Type"] == "Mandatory" and v != "Pass":
            stops.append(f"{name} ({v})")
    problems += [f"{i}: not in the criteria file" for i in got]
    if stops:
        extra = "Next stage: 04_or1-decision, without a ROM. Stopped by: " + "; ".join(stops)
    else:
        extra = "Next stage: 03_rom"
    print(extra)
    if not problems:
        file_clarify(folder)
    verdict(folder, "02_qualification", problems, extra)


def outline(folder):
    return table(folder / "05_bid-plan/response-outline.md", "File")


def assemble(bid):
    folder = find(bid)
    parts = []
    for row in outline(folder):
        if row["File"].endswith(".md"):
            text = COMMENT.sub("", body(read(folder / "08_full-response/sections" / row["File"])))
            text = re.sub(r"[ \t]+$", "", text, flags=re.M).strip()
            parts.append(f"# {row[HEADING]}\n\n{text}")
    path, text = folder / "08_full-response/response.md", "\n\n".join(parts)
    changed = path.is_file() and read(path).strip() != text.strip()
    write(path, text)
    if changed:
        reopen(folder, ("09_review", "10_submission"), "the response text changed after this check")


def coverage(bid, stage):
    if stage not in ("07_draft", "08_full-response"):
        sys.exit("STAGE is 07_draft or 08_full-response")
    folder, problems, where = find(bid), [], {}
    final = stage.startswith("08")
    reqs = table(folder / "01_intake/requirements.md", "Class")
    known = {r["ID"] for r in reqs}
    if not reqs:
        problems.append("requirements.md has no requirements")
    rows = outline(folder)
    if not rows:
        problems.append("response-outline.md has no rows")
    for row in rows:
        name, planned = row["File"], set(REQ.findall(row["Requirements"]))
        if not name.endswith(".md"):
            if (folder / stage / "attachments" / name).is_file():
                for r in planned:
                    where.setdefault(r, []).append(name)
            elif final:
                problems.append(f"attachments/{name}: missing")
            continue
        path = folder / stage / "sections" / name
        if not path.is_file():
            problems.append(f"sections/{name}: missing")
            continue
        raw = read(path)
        tags = {r for c in COMMENT.findall(raw) for r in REQ.findall(c)}
        for r in tags:
            where.setdefault(r, []).append(name)
        problems += [f"{name}: planned to answer {r} but no paragraph is tagged" for r in sorted(planned - tags)]
        problems += [f"{name}: tag {r} is not in requirements.md" for r in sorted(tags - known)]
        words = len(COMMENT.sub("", body(raw)).split())
        limit = row["Max words"].replace(",", "").replace(" ", "")
        if limit and not limit.isdigit():
            problems.append(f"{name}: Max words must be a number or blank, not '{row['Max words']}'")
        elif limit and words > int(limit):
            problems.append(f"{name}: {words} words, limit {limit}")
        left = raw.count("TO CONFIRM")
        if left:
            problems.append(f"{name}: {left} TO CONFIRM left")
        for n, line in enumerate(raw.splitlines(), 1):
            if MONEY.search(COMMENT.sub("", line)) and "money-ok" not in line:
                problems.append(f"{name}:{n}: contains an amount")
        if final and not re.search(r"^status:\s*complete\b", raw, re.M):
            problems.append(f"{name}: status is not complete")
    lines = ["<!-- generated by _tools/bid.py; do not edit -->", "# Compliance matrix", "",
             "| ID | Class | Requirement | Answered in | Source |", "|---|---|---|---|---|"]
    for r in reqs:
        text = next(v for k, v in r.items() if k.startswith("Requirement"))
        if r["Class"] not in ("Mandatory", "Scored", "Optional"):
            problems.append(f"{r['ID']}: Class must be Mandatory, Scored or Optional")
        gone = "withdrawn" in r["Notes or ambiguity"].lower()
        if r["ID"] not in where and r["Class"] != "Optional" and not gone:
            problems.append(f"{r['ID']} ({r['Class']}): not answered anywhere")
        cell = ", ".join(where.get(r["ID"], [])) or ("withdrawn" if gone else "NOT ANSWERED")
        lines.append("| " + " | ".join(c.replace("|", "\\|") for c in (r["ID"], r["Class"], text, cell, r["Source"])) + " |")
    write(folder / stage / "compliance-matrix.md", "\n".join(lines))
    if final:
        verdict(folder, stage, problems)
    for p in problems:
        print("  -", p)
    print(f"{len(problems)} gap(s). The mid-point checkpoint decides; check.md was not written.")


def brief(bid, stage):
    folder, problems = find(bid), []
    if stage not in STAGES:
        sys.exit("STAGE is one of: " + ", ".join(STAGES))
    text = read(folder / stage / "brief.md").strip()
    for part in ("**Your action:**", "**Who:**", "**By:**", "## What you need to know", "## How to answer", "**After a pass:**"):
        if part not in text:
            problems.append(f"no {part}")
    if re.search(r"\{[^}]*\}", text):
        problems.append("a {placeholder} is left")
    words = len(text.split())
    if words > 200:
        problems.append(f"{words} words, limit 200")
    points = re.findall(r"^\d+\. .+$", text.partition("## What you need to know")[2].partition("\n## ")[0], re.M)
    if not 1 <= len(points) <= 5:
        problems.append(f"{len(points)} points, need 1 to 5")
    problems += [f"no source in brackets at the end: {p[:60]}" for p in points if not re.search(r"\([^()]+\)\.?$", p)]
    others = [p for p in folder.rglob("*.md") if p.name != "brief.md"]
    others.append(ROOT / "stages/02_qualification/references/qualification-criteria.md")
    ids = re.compile(r"\b(?:R|Q|A|AM|F)-\d+\b")
    known = {i for p in others for i in ids.findall(p.read_text(encoding="utf-8-sig"))}
    problems += [f"{i} is not in this bid's files" for i in sorted(set(ids.findall(text)) - known)]
    if problems:
        sys.exit("\n".join(["fix the brief before showing it:"] + [f"  - {p}" for p in problems]))
    print(text)


def freeze(bid, verify=False):
    folder = find(bid) / "10_submission"
    files = sorted(p for p in (folder / "pack").rglob("*") if p.is_file())
    if not files:
        sys.exit("pack/ is empty")
    now = "\n".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(folder).as_posix()}" for p in files)
    if not verify:
        return write(folder / "manifest.txt", now)
    if read(folder / "manifest.txt").strip() != now:
        sys.exit("STOP: pack/ has changed since it was frozen. Freeze and check it again.")
    print(f"pack/ matches its manifest: {len(files)} file(s)")


def contracts():
    problems = []
    entry = len((ROOT / "AGENTS.md").read_text(encoding="utf-8"))
    made = {"CONTEXT.md", "00_buyer-pack/"}
    for before, stage in zip([None] + STAGES, STAGES):
        here = ROOT / "stages" / stage
        text = read(here / "CONTEXT.md")
        for h in ("Inputs", "Process", "Outputs", "Check"):
            if f"\n## {h}\n" not in text:
                problems.append(f"{stage}: no ## {h}")
        inputs = text.split("## Inputs")[1].split("## Process")[0]
        for p in re.findall(r"`bids/\{bid\}/([^`]*)`", inputs):
            if p not in made:
                problems.append(f"{stage}: reads {p}, which no earlier stage writes")
        if before and f"`bids/{{bid}}/{before}/check.md`" not in inputs:
            problems.append(f"{stage}: does not read {before}/check.md")
        size = entry + len(text) + sum(len((here / p).read_text(encoding="utf-8"))
                                       for p in re.findall(r"`((?:\.\./|references/)[^`]+)`", inputs) if (here / p).is_file())
        print(f"  {stage:<18} about {size // 4:>5} tokens before the bid's own files")
        if size // 4 > 8000:
            problems.append(f"{stage}: factory files alone exceed 8,000 tokens")
        outputs = text.split("## Outputs")[1].split("## Check")[0]
        for p in re.findall(r"^- `([^`]+)`", outputs, re.M):
            made.add(f"{stage}/{p.split('/')[0] + '/' if '/' in p else p}")
        if "- `brief.md`" not in outputs or "action-brief.md" not in inputs:
            problems.append(f"{stage}: does not end with an action brief")
        made |= {f"{stage}/check.md", f"{stage}/"}
    for p in problems:
        print("  -", p)
    print(f"{len(STAGES)} contracts, {len(problems)} problem(s)")
    sys.exit(1 if problems else 0)


def main():
    a = sys.argv[1:]
    calls = {("new", 2): new, ("status", 1): status, ("status", 2): status, ("qualify", 2): qualify,
             ("assemble", 2): assemble, ("coverage", 3): coverage, ("brief", 3): brief, ("freeze", 2): freeze, ("contracts", 1): contracts}
    if a[:1] == ["freeze"] and a[2:] == ["--verify"]:
        return freeze(a[1], True)
    if not a or (a[0], len(a)) not in calls:
        sys.exit(__doc__)
    calls[a[0], len(a)](*a[1:])


if __name__ == "__main__":
    main()
