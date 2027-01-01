"""Run the book's examples, cross-reference checks and exercises offline."""
import csv
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
FENCE = re.compile(r"^```([^\n]*)\n(.*?)^```[ \t]*$", re.M | re.S)
LINK = re.compile(r"\]\(([^)\n]+)\)")


def run(args, cwd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")
    proc = subprocess.run([sys.executable, "-B", *args], cwd=cwd, env=env,
                          text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          timeout=50)
    if proc.returncode:
        raise RuntimeError(f"Failed {args} in {cwd}\n{proc.stdout}")
    return proc.stdout


def check_docs():
    lessons = sorted((ROOT / "lessons").glob("*.md"))
    assert [int(p.name[:2]) for p in lessons] == list(range(1, 21))
    snippets = diagrams = links = 0
    with tempfile.TemporaryDirectory() as temp:
        for path in sorted(ROOT.rglob("*.md")):
            if any(part in {".venv", ".git", "node_modules"} for part in path.relative_to(ROOT).parts):
                continue
            md = path.read_text(encoding="utf-8")
            blocks = FENCE.findall(md)
            assert len(blocks) * 2 == len(re.findall(r"^```", md, re.M)), path
            for href in LINK.findall(FENCE.sub("", md)):
                if href.startswith(("https://", "http://", "mailto:", "#")):
                    continue
                target = (path.parent / unquote(href.split("#")[0])).resolve()
                assert ROOT in target.parents and target.exists(), (path, href)
                links += 1
            for lang, block in blocks:
                if lang == "mermaid":
                    assert block.lstrip().startswith(("flowchart ", "sequenceDiagram", "stateDiagram", "graph ")), path
                    diagrams += 1
                if lang == "json":
                    json.loads(block)
                if lang == "python" and path in lessons:
                    snippets += 1
                    demo = Path(temp) / "example.py"
                    demo.write_text(block, encoding="utf-8")
                    print(f"Example {snippets:02}  {path.name}", flush=True)
                    run([demo.name], temp)
                    if "class CountTests(" in block:
                        run(["-m", "unittest", "example"], temp)
    print(f"{len(lessons)} lessons, {snippets} Python examples, "
          f"{links} local links and {diagrams} Mermaid blocks (structure only)")


def check_research():
    with (ROOT / "research/jobs.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len({row["url"] for row in rows}) == 35
    assert all(row["url"].startswith("https://") for row in rows)
    source = (ROOT / "research/README.md").read_text(encoding="utf-8")
    for row in rows:
        assert row["url"] in source
    core = [row for row in rows if row["group"] == "Mục tiêu"]
    assert len(core) == 12
    for key in list(rows[0])[-8:]:
        values = [row[key] for row in core]
        assert set(values) <= set("RLV+-")
        summary = "| " + key + " | " + " | ".join(str(values.count(v)) for v in "RLV+")
        assert summary + f" | {12 - values.count('-')}/12 |" in source, key
    print("35 role sources and 8 skills cross-checked against the tables")


def check_labs():
    total = 0
    labs = sorted(folder for folder in (ROOT / "labs").iterdir()
                  if folder.is_dir() and not folder.name.startswith((".", "_")))
    assert len(labs) == 6
    for folder in labs:
        assert (folder / "README.md").is_file()
        for path in folder.rglob("*.json*"):
            raw = path.read_text(encoding="utf-8")
            if path.suffix == ".jsonl":
                for line in raw.splitlines():
                    json.loads(line)
            elif path.suffix == ".json":
                json.loads(raw)
        run([str(folder / "demo.py")], ROOT)
        result = run(["-m", "unittest", "discover", "-s", str(folder)], ROOT)
        found = re.search(r"Ran (\d+) test", result)
        assert found and int(found.group(1)) > 0, result
        total += int(found.group(1))
        print(f'{folder.name}: {found.group(1)} tests passed')
    print(f"{total} lab tests passed, {len(labs)} offline demos")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O or PYTHONOPTIMIZE to enable checks.")
    check_research()
    check_docs()
    check_labs()
