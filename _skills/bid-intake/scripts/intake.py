#!/usr/bin/env python3
"""Set up a bid from a buyer's files and check its intake. Standard library; pypdf or pdftotext for PDFs.

    python intake.py start --bid NAME --files PATH [PATH ...] [--workspace DIR | --new-workspace DIR]
    python intake.py text BID_FOLDER [--out DIR]
    python intake.py check BID_FOLDER

Exit code 1 means it could not be done, or the check found a problem.
"""
import argparse
import hashlib
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(encoding="utf-8")
    except Exception:
        pass

SKILL = Path(__file__).resolve().parent.parent
BUNDLE = SKILL / "assets" / "workspace"
SAVED = SKILL / "workspace-path.txt"
SIX = {"intake-summary.md": "File", "requirements.md": "Class", "response-action-list.md": "Class",
       "key-dates.md": "Status", "questions.md": "Status", "amendments.md": "ID"}
MAY_BE_EMPTY = {"questions.md", "amendments.md"}


def is_workspace(p):
    return (p / "_tools/bid.py").is_file() and (p / "stages/01_intake/CONTEXT.md").is_file()


def find_workspace(given, create):
    if given:
        p = Path(given).expanduser().resolve()
        return p if is_workspace(p) else sys.exit(f"not a bid workspace: {p}")
    here = Path.cwd().resolve()
    for p in (here, *here.parents):
        if is_workspace(p) and p != BUNDLE:
            return p
    if SAVED.is_file():
        p = Path(SAVED.read_text(encoding="utf-8").strip())
        if is_workspace(p):
            return p
        print(f"note: the workspace recorded at install is gone: {p}")
    if not create:
        sys.exit("no workspace found: pass --workspace DIR, or --new-workspace DIR to create one")
    p = Path(create).expanduser().resolve()
    if is_workspace(p):
        return p
    if p.exists() and any(p.iterdir()):
        sys.exit(f"{p} already has other files in it; choose an empty or new folder")
    if not is_workspace(BUNDLE):
        sys.exit("this copy of the skill has no bundled workspace; build it with _tools/build_skill.py")
    shutil.copytree(BUNDLE, p, dirs_exist_ok=True)
    print(f"created a new workspace: {p}")
    return p


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def start(a):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", a.bid):
        sys.exit("bid name: lowercase letters, digits and hyphens, e.g. 2027-01-contoso-portal")
    pairs = {}
    for given in a.files:
        src = Path(given).expanduser()
        if not src.exists():
            sys.exit(f"not found: {given}")
        for f in [src] if src.is_file() else sorted(src.rglob("*")):
            rel = Path(f.name) if src.is_file() else f.relative_to(src)
            if not f.is_file() or f.is_symlink() or f.name.lower() in ("thumbs.db", "desktop.ini") \
                    or f.name.startswith("~$") or any(x.startswith(".") for x in rel.parts):
                continue
            if str(rel).lower() in {str(k).lower() for k in pairs}:
                sys.exit(f"two files would both be called {rel}; rename one")
            pairs[rel] = f
    if not pairs:
        sys.exit("no files there")
    ws = find_workspace(a.workspace, a.new_workspace)
    bid = ws / "bids" / a.bid
    if bid.exists():
        sys.exit(f"the bid already exists: {bid}")
    if subprocess.run([sys.executable, str(ws / "_tools/bid.py"), "new", a.bid], cwd=ws, stdout=subprocess.DEVNULL).returncode:
        sys.exit("bid.py could not create the record")
    for rel, f in pairs.items():
        to = bid / "00_buyer-pack" / rel
        to.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, to)
        if digest(f) != digest(to):
            sys.exit(f"copy differs from the original: {rel}")
    print(f"WORKSPACE {ws}\nBID {bid}\ncopied {len(pairs)} file(s):")
    for rel in pairs:
        print("  -", rel.as_posix())


def pdf_pages(p):
    try:
        import pypdf
        return [page.extract_text() or "" for page in pypdf.PdfReader(str(p)).pages]
    except ImportError:
        pass
    if shutil.which("pdftotext"):
        got = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(p), "-"], capture_output=True)
        if got.returncode == 0:
            return got.stdout.decode("utf-8", "replace").split("\f")[:-1]
    raise RuntimeError("no PDF reader here: install pypdf")


def xml_text(data, para, text):
    return "\n".join("".join(t.text or "" for t in node.iter() if t.tag.endswith("}" + text))
                     for node in ET.fromstring(data).iter() if node.tag.endswith("}" + para))


def pages(p):
    """The document's text as a list of pages; a format without pages is one page."""
    kind = p.suffix.lower()
    if kind == ".pdf":
        got = pdf_pages(p)
    elif kind in (".docx", ".pptx", ".xlsx"):
        with zipfile.ZipFile(p) as z:
            names = z.namelist()
            if kind == ".docx":
                parts = [n for n in names if re.fullmatch(r"word/(document|footnotes|header\d*|footer\d*)\.xml", n)]
                got = ["\n".join(xml_text(z.read(n), "p", "t") for n in sorted(parts))]
            elif kind == ".pptx":
                slides = sorted((n for n in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)),
                                key=lambda n: int(re.search(r"\d+", n)[0]))
                got = [xml_text(z.read(n), "p", "t") for n in slides]
            else:
                shared = [ "".join(t.text or "" for t in si.iter() if t.tag.endswith("}t"))
                           for si in ET.fromstring(z.read("xl/sharedStrings.xml"))] if "xl/sharedStrings.xml" in names else []
                got = []
                for n in sorted((n for n in names if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n)),
                                key=lambda n: int(re.search(r"\d+", n)[0])):
                    rows = []
                    for r in (e for e in ET.fromstring(z.read(n)).iter() if e.tag.endswith("}row")):
                        cells = []
                        for c in r:
                            v = "".join(t.text or "" for t in c.iter() if t.tag.endswith(("}v", "}t")))
                            cells.append(shared[int(v)] if c.get("t") == "s" and v else v)
                        rows.append(" | ".join(cells))
                    got.append("\n".join(rows))
    elif kind in (".txt", ".md", ".csv"):
        got = [p.read_text(encoding="utf-8-sig", errors="replace")]
    else:
        raise RuntimeError("format not supported here")
    if not "".join(got).strip():
        raise RuntimeError("no text in it, probably a scan")
    return got


def pack(bid):
    folder = bid / "00_buyer-pack"
    files = sorted(f for f in folder.rglob("*") if f.is_file())
    if not files:
        sys.exit(f"no buyer files in {folder}")
    return {f.relative_to(folder).as_posix(): f for f in files}


def text_folder(bid):
    return Path(tempfile.gettempdir()).resolve() / f"bid-text-{bid.name}"


def text(a):
    bid = Path(a.bid_folder).resolve()
    out = Path(a.out).resolve() if a.out else text_folder(bid)
    out.mkdir(parents=True, exist_ok=True)
    unread = []
    for name, f in pack(bid).items():
        try:
            got = pages(f)
        except Exception as e:
            unread.append(f"{name}: {e}")
            continue
        to = out / (re.sub(r"[\\/]", "__", name) + ".txt")
        to.write_text("\n".join(f"=== page {i} ===\n{t.strip()}" for i, t in enumerate(got, 1)), encoding="utf-8")
        blank = [str(i) for i, t in enumerate(got, 1) if not t.strip()]
        print(f"{to}  ({len(got)} page(s), about {sum(map(len, got)) // 4} tokens)"
              + (f"  pages with no text, look at them: {', '.join(blank)}" if blank else ""))
    if unread:
        print("UNREAD, use other means:")
        for u in unread:
            print("  -", u)


def table(path, need):
    head, rows = None, []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.lstrip().startswith("|"):
            if head:
                break
            continue
        cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
        if head is None:
            head = cells if need in cells else None
        elif not all(re.fullmatch(r":?-+:?", c) for c in cells):
            if len(cells) != len(head):
                raise ValueError(f"row has {len(cells)} cells, header has {len(head)}: {line.strip()[:70]}")
            rows.append(dict(zip(head, cells)))
    if head is None:
        raise ValueError(f"no table with a '{need}' column")
    return rows


def norm(s):
    """Letters and digits only: extraction changes spaces, bullets, dashes and quote marks."""
    return "".join(c for c in unicodedata.normalize("NFKC", s).lower() if c.isalnum())


def check(a):
    bid = Path(a.bid_folder).resolve()
    here, files = bid / "01_intake", pack(bid)
    problems, unsure, got = [], [], {}
    for name, need in SIX.items():
        try:
            got[name] = table(here / name, need)
            if not got[name] and name not in MAY_BE_EMPTY:
                problems.append(f"{name}: its table is empty")
        except (OSError, ValueError) as e:
            problems.append(f"{name}: {'missing' if isinstance(e, OSError) else e}")
    register = " ".join(r["File"] for r in got.get("intake-summary.md", []))
    problems += [f"intake-summary.md: {n} is not in the source register" for n in files if Path(n).name not in register]
    for name in ("requirements.md", "response-action-list.md", "questions.md", "amendments.md"):
        ids = [r["ID"] for r in got.get(name, [])]
        problems += [f"{name}: {i} appears twice" for i in sorted({i for i in ids if ids.count(i) > 1})]
    known = {Path(n).name: n for n in files}
    if (here / "requirements.md").is_file():
        for short, full in re.findall(r"\*\*([^*]+)\*\* is `([^`]+)`", (here / "requirements.md").read_text(encoding="utf-8-sig")):
            if Path(full).name in known:
                known[short] = known[Path(full).name]
            else:
                problems.append(f"requirements.md: {short} names {full}, which is not in the buyer pack")
    cache, good = {}, 0
    for r in got.get("requirements.md", []):
        rid, source = r["ID"], r["Source"].replace("`", "")
        quote = next(v for k, v in r.items() if k.startswith("Requirement"))
        if r["Class"] not in ("Mandatory", "Scored", "Optional"):
            problems.append(f"{rid}: Class must be Mandatory, Scored or Optional")
        name = max((k for k in known if source.startswith(k)), key=len, default=None)
        if not name:
            problems.append(f"{rid}: source does not start with a buyer file: {source[:60]}")
            continue
        full = known[name]
        if full not in cache:
            try:
                cache[full] = [norm(t) for t in pages(files[full])]
            except Exception as e:
                cache[full] = None
                unsure.append(f"{full}: {e}; its quotes were not checked")
        doc = cache[full]
        if doc is None:
            continue
        m = re.search(r"\bpp?\.\s*(\d+)(?:\s*[-\u2013]\s*(\d+))?", source[len(name):])
        paged = files[full].suffix.lower() in (".pdf", ".pptx", ".xlsx")
        if paged and not m:
            problems.append(f"{rid}: no page in its source")
            continue
        first, last = (int(m[1]), int(m[2] or m[1])) if paged else (1, len(doc))
        area = "".join(doc[max(first, 1) - 1:last])
        parts = [norm(x) for x in re.split(r"\u2026|\.\.\.", quote) if norm(x)]
        if parts and all(x in area for x in parts):
            good += 1
        else:
            spots = [str(i) for i, t in enumerate(doc, 1) if parts and all(x in t for x in parts)]
            problems.append(f"{rid}: quote not found on the page cited" + (f"; it is on page {', '.join(spots)}" if spots else ""))
    if (bid / "01_intake/check.md").exists():
        print("note: check.md exists, so this intake has already been through its check")
    for u in unsure:
        print("  ? ", u)
    for p in problems:
        print("  -", p)
    print(f"{good} of {len(got.get('requirements.md', []))} quotes confirmed, {len(problems)} problem(s). "
          "Notes, classes and dates still need a reader.")
    if not problems and text_folder(bid).is_dir():
        shutil.rmtree(text_folder(bid))
        print("deleted the temporary text copies")
    sys.exit(1 if problems else 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="do", required=True)
    s = sub.add_parser("start")
    s.add_argument("--bid", required=True)
    s.add_argument("--files", nargs="+", required=True)
    where = s.add_mutually_exclusive_group()
    where.add_argument("--workspace")
    where.add_argument("--new-workspace")
    t = sub.add_parser("text")
    t.add_argument("bid_folder")
    t.add_argument("--out")
    sub.add_parser("check").add_argument("bid_folder")
    a = ap.parse_args()
    {"start": start, "text": text, "check": check}[a.do](a)


if __name__ == "__main__":
    main()
