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
    modules = sorted((ROOT / "agents").glob("[0-9][0-9]-*.md"))
    assert [int(p.name[:2]) for p in modules] == list(range(1, 9))
    toc = (ROOT / "agents/README.md").read_text(encoding="utf-8")
    assert all("](" + m.name + ")" in toc for m in modules)
    snippets = diagrams = links = 0
    with tempfile.TemporaryDirectory() as temp:
        for path in sorted(ROOT.rglob("*.md")):
            if any(part in {".venv", ".git", "node_modules"} for part in path.relative_to(ROOT).parts):
                continue
            md = path.read_text(encoding="utf-8")
            blocks = FENCE.findall(md)
            assert len(blocks) * 2 == len(re.findall(r"^```", md, re.M)), path
            for href in LINK.findall(FENCE.sub("", md)):
                if href.startswith(("https://", "http://", "mailto:")):
                    continue
                file, _, anchor = href.partition("#")
                target = (path.parent / unquote(file)).resolve() if file else path
                assert ROOT in target.parents and target.exists(), (path, href)
                if anchor:
                    linked = target.read_text(encoding="utf-8")
                    headings = re.findall(r"^#+ (.*)$", linked, re.M)
                    ids = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
                    ids.update(re.findall(r'<a id="([^"]+)"', linked))
                    assert unquote(anchor) in ids, (path, href)
                links += 1
            for lang, block in blocks:
                if lang == "mermaid":
                    assert block.lstrip().startswith(("flowchart ", "sequenceDiagram", "stateDiagram", "graph ")), path
                    diagrams += 1
                if lang == "json":
                    json.loads(block)
                if lang == "python":
                    snippets += 1
                    demo = Path(temp) / "example.py"
                    demo.write_text(block, encoding="utf-8")
                    print(f"Example {snippets:02}  {path.name}", flush=True)
                    stdout = run([demo.name], temp)
                    if path.name == "frontier.md":
                        if "def rank(" in block:
                            for result in ("2 direct 7 4 7 1757 [3, 5, 6]", "2 split 6 5 13 1745 [6, 7]",
                                           "3 direct 7 6 7 2603 [3]", "3 split 7 7 13 2613 []",
                                           "2 all 7 7 0 49231 []"):
                                assert result in stdout.splitlines(), stdout
                        elif "def shipment(" in block:
                            assert stdout.strip().endswith("3283 51"), stdout
                        elif "def verdict(" in block:
                            assert stdout.splitlines() == [
                                "full 4 3664 []", "blind 1 952 [('A', 4), ('B', 5)]",
                                "revision 2 1856 [('B', 5)]", "checked 3 2760 []"], stdout
                    if "class CountTests(" in block:
                        run(["-m", "unittest", "example"], temp)
    print(f"{len(lessons)} core lessons + {len(modules)} agent modules, {snippets} Python examples, "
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
    assert len(labs) == 10
    assert "RESOURCES.md" in LINK.findall((ROOT / "README.md").read_text(encoding="utf-8"))
    toc = (ROOT / "RESOURCES.md").read_text(encoding="utf-8")
    assert all(f"](labs/{lab.name}/README.md)" in toc for lab in labs)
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


def check_agent_examples():
    """Keep the classroom comparisons tied to the actual offline runs."""
    guide = (ROOT / "agents/04-retrieval.md").read_text(encoding="utf-8")
    rag = "labs/agentic-rag/demo.py"
    results = run([rag], ROOT).splitlines()[1:]
    assert len(results) == 5
    for line in results:
        strategy, score, _, _, calls, records, *_ = line.split()
        assert f"`{strategy}` | {score} | {calls} | {records} |" in guide, line
    bridge = run(["labs/durable-agent/export_trace.py"], ROOT)
    assert "baseline   • đạt 2/3" in bridge and "candidate  • đạt 3/3" in bridge
    assert "REVIEW" in bridge
    trace = run(["labs/trace-evals/demo.py"], ROOT)
    assert "baseline • đạt 8/15" in trace and "candidate • đạt 11/15" in trace
    assert "HOLD" in trace
    trial = run(["labs/migration-gate/demo.py", "--trial"], ROOT)
    result = json.loads(trial.split("\n", 1)[1])
    assert result["steps"] == 6 and result["outcome"] == "ready_for_review"
    print("Verified agent lab comparisons, SQLite receipts and recorded CLI trial")


def check_solutions(cards):
    folder = ROOT / "practice/solutions"
    for path in folder.glob("*.py"):
        compile(path.read_text(encoding="utf-8"), path.name, "exec")
    result = run(["practice/solutions/run.py"], ROOT)
    solved = [line.split(" • ", 1)[0] for line in result.splitlines() if " • " in line]
    assert solved == [card["id"] for card in cards], solved
    assert "Đã chạy 40 bài đối chiếu" in result
    assert "18/18" in result and "23/23" in result
    assert "5/5" in run(["projects/quotes/analytics.py", "--reference", "--strict"], ROOT)
    assert "failed 0 of 128" in run(["projects/quotes/counterexamples.py", "--reference", "--seed", "73"], ROOT)
    assert "'exact': 4, 'abstain': 2" in run(["projects/quotes/mailbench.py"], ROOT)
    assert "31/31" in run(["projects/quotes/grade.py", "--reference", "--strict"], ROOT)
    run(["-m", "unittest", "discover", "-s", "projects/quotes"], ROOT)
    assert "7/7" in run(["practice/detect/grade.py", "--reference", "--strict"], ROOT).splitlines()[0]
    print("Verified 40 worked examples in order and all 7 injected cache faults")


def check_live():
    lab = (ROOT / "deep/retrieval-lab.md").read_text(encoding="utf-8")
    sql = (ROOT / "live/r2.sql").read_text(encoding="utf-8")
    assert ("sql", sql) in FENCE.findall(lab), "R2 SQL differs from executable fixture"
    output = run(["-m", "unittest", "discover", "-s", "live"], ROOT)
    found = re.search(r"Ran (\d+) test", output)
    assert found and int(found[1]) > 0, output
    replay = run(["live/replay.py"], ROOT)
    assert "Đã tính lại" in replay and "HOLD" in replay, replay
    scores = run(["live/score.py"], ROOT)
    assert scores.count("• validation") == 4 and scores.count("• extension") == 2
    assert scores.count("• semantic") == 2 and scores.count("• exam") == 1
    tables = run(["live/tables.py"], ROOT)
    assert tables == (ROOT / "live/measurements/README.md").read_text(encoding="utf-8"), (
        "Rebuild comparison tables with python3 -B live/tables.py")
    print("Verified all nine recorded model runs, selected sources, ticket flags and score tables")
    report = run(["live/study_report.py"], ROOT)
    folder = ROOT / "live/studies"
    assert report == (folder / "README.md").read_text(encoding="utf-8"), (
        "Rebuild the transfer study with python3 -B live/study_report.py")
    print(f"Replayed {len(list(folder.glob('*.txt')))} transfer runs and checked all tables")
    assert "Chưa chạy model" in run(["live/media.py"], ROOT)
    assert "Chạy với --live" in run(["live/run.py"], ROOT)
    print(f"Live lab offline checks: {found[1]} tests passed, verified recorded RAG, OCR and ASR")


def check_navigation(cards, pages, syllabus):
    """Follow both lesson links and solution detours in the order used for practice."""
    index = ROOT / "practice/map.md"
    home = ROOT / "README.md"
    start = LINK.findall(home.read_text(encoding="utf-8"))
    assert start[0] == "https://lehoangnnx.github.io/ai-engineering/"
    assert start[1:3] == [pages[0].relative_to(ROOT).as_posix(), "practice/map.md"]
    assert re.findall(r"^\| \[(\w{2}) · ", syllabus, re.M) == [row["id"] for row in cards]
    final = ROOT / "practice/release/README.md"

    def destinations(page, line):
        return [(page.parent / url.split("#")[0]).resolve() if not url.startswith("#") else page
                for url in LINK.findall(line)]

    for i, (card, page) in enumerate(zip(cards, pages)):
        key = card["id"]
        before = pages[i - 1] if i else home
        after = pages[i + 1] if i + 1 < len(pages) else final
        body = page.read_text(encoding="utf-8")
        top, bottom = body.splitlines()[2], body.strip().splitlines()[-1]
        assert f"{i+1:02}/40" in top and f"{i+1:02}/40" in bottom, key
        assert destinations(page, top) == [before, index, after, page], key
        assert destinations(page, bottom)[:2] == [before, index], key
        assert top.endswith("](#tu-kiem-tra)") and f"learn.py --done {key}`" in body, key
        assert body.count('<details>') == body.count('</details>'), key
        footer = body.split('<a id="tu-kiem-tra"></a>')[1]
        assert destinations(page, footer.split("</details>")[-1])[:3] == [after, before, index], key
        answer, = [u for u in LINK.findall(footer) if u.endswith("#bai-" + key.lower())]
        path, anchor = answer.split("#")
        solution = (page.parent / path).resolve()
        section = solution.read_text(encoding="utf-8").split(f'<a id="{anchor}"></a>')[1]
        section = section.split('<a id="bai-')[0].rstrip()
        back = section.splitlines()[-1]
        assert "#tu-kiem-tra)" in back and destinations(solution, back) == [page, after], key
    print("Verified course navigation from home through 40 lessons and 40 solution detours")



def check_practice():
    practice = ROOT / "practice"
    with (practice / "checkpoints.csv").open(encoding="utf-8", newline="") as f:
        cards = list(csv.DictReader(f))
    syllabus = (practice / "map.md").read_text(encoding="utf-8")
    linked = []
    deep = (ROOT / "deep/README.md").read_text(encoding="utf-8")
    for row in cards:
        key = row["id"]
        line, = [line for line in syllabus.splitlines() if line.startswith(f"| [{key} · ")]
        target, = LINK.findall(line.split("|")[1])
        page = (practice / target).resolve()
        assert ROOT in page.parents and page.is_file()
        body = page.read_text(encoding="utf-8")
        assert f"--topic {key} --quiz" in body and row["task"] in body and row["task"] in line, key
        assert f"#bai-{key.lower()})" in body and f"solutions/run.py --topic {key}`" in body, key
        dependencies = LINK.findall(line.split("|")[2])
        assert all((practice / p.split("#")[0]).resolve() in linked for p in dependencies), key
        if ROOT / "deep" in page.parents:
            assert f"]({page.relative_to(ROOT / 'deep').as_posix()})" in deep, key
        linked.append(page)
    assert len(set(linked)) == len(linked) == 40
    check_navigation(cards, linked, syllabus)
    check_solutions(cards)
    wire = run(["deep/mcp/demo.py", "--wire"], ROOT)
    assert "JSON-RPC -32602" in wire and "JSON-RPC -32022" in wire and "tool_error" in wire
    simulation = run(["deep/reports/demo.py"], ROOT)
    assert "base 1/6 credits 21" in simulation and "pause 6/6 credits 15" in simulation
    assert "437 / 3125" in run(["labs/trace-evals/paired.py"], ROOT)
    assert "0 / 4" in run(["labs/trace-evals/paired.py", "--unit", "tenant"], ROOT)
    total = 0
    for folder in (practice, practice / "workflow", practice / "release", practice / "detect", ROOT / "deep/mcp", ROOT / "deep/reports"):
        output = run(["-m", "unittest", "discover", "-s", str(folder)], ROOT)
        found = re.search(r"Ran (\d+) test", output)
        assert found and int(found[1]) > 0, output
        total += int(found[1])
    for folder, count in [("workflow", 18), ("release", 23)]:
        result = run([f"practice/{folder}/grade.py", "--reference", "--strict"], ROOT)
        assert f"{count}/{count}" in result.splitlines()[0], result
    print(f"40 practice topics, 80 recall prompts, {total} tests passed, "
          "reference solutions passed 18/18 and 23/23")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O or PYTHONOPTIMIZE to enable checks.")
    check_research()
    check_docs()
    check_labs()
    check_agent_examples()
    check_practice()
    check_live()
    print(run(["projects/triage/test_policy.py"], ROOT).strip())
    print(run(["projects/triage/verify_triage.py"], ROOT).strip())
    print(run(["scripts/intent_check.py"], ROOT).strip())
    print(run(["scripts/payer_check.py"], ROOT).strip())
    print(run(["scripts/refund_check.py"], ROOT).strip())
    print(run(["projects/architecture/test_workshop.py"], ROOT).strip())
    print(run(["scripts/field_report.py"], ROOT).strip())
    output = run(["projects/systems/grade.py", "--reference", "--strict"], ROOT)
    assert output.splitlines() == [f"D{i} {n}/{n}" for i,n in enumerate([5,6,7,6,6,6,6],1)], output
    print("Verified 42 system contracts across D1-D7")
