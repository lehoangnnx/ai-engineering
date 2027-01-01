"""A bounded patch agent. Model output can only select reviewed edit templates."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
from xml.etree import ElementTree
from decide import choose

SOURCE = """def total(qty, price, discount):
    return qty * ((price * (100-discount) + 50) // 100)
"""
OPTIONS = {
    "round_line":"(qty * price * (100-discount) + 50) // 100",
    "truncate":"qty * price * (100-discount) // 100",
    "round_unit":"qty * ((price * (100-discount) + 50) // 100)",
}
TEST = """from price import total

def test_normal():
    assert total(120,50000,10)==5400000

def test_half():
    assert total(7,101,50)==354

def test_unseen():
    assert total(9,101,50)==455

def test_small():
    assert total(3,102,80)==61
"""


def run(out):
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        src = folder/"price.py"
        tests = folder/"test_price.py"
        src.write_text(SOURCE)
        tests.write_text(TEST)
        def execute(*cmd):
            return subprocess.run(cmd,cwd=tmp,env={"PATH":os.environ["PATH"],"HOME":tmp,
                "PYTEST_DISABLE_PLUGIN_AUTOLOAD":"1","GIT_CONFIG_NOSYSTEM":"1"},
                text=True,capture_output=True,timeout=25)
        def git(*args):
            p = execute("git",*args)
            assert p.returncode==0,p.stderr
            return p.stdout
        git("init","-q")
        git("add","price.py","test_price.py")
        git("-c","user.email=lab@example.invalid","-c","user.name=Lab","commit","-qm","fixture")
        def check():
            p = execute(sys.executable,"-B","-m","pytest","-q","--junitxml=report.xml","test_price.py")
            assert p.returncode in (0,1),p.stdout
            cases = ElementTree.parse(folder/"report.xml").findall(".//testcase")
            assert {c.attrib["name"] for c in cases}=={"test_normal","test_half","test_unseen","test_small"}
            assert tests.read_text()==TEST
            return p.returncode,[c.attrib["name"] for c in cases if len(c)]
        code,errors = check()
        assert code==1 and "test_half" in errors
        baseline = list(errors)
        attempts = []
        remaining = dict(OPTIONS)
        while errors and remaining:
            choice = choose("Choose the formula which rounds the entire line once, half up, to VND.",
                            {"source":src.read_text(),"failed":errors,"options":remaining},list(remaining))
            src.write_text("def total(qty, price, discount):\n    return "+remaining.pop(choice)+"\n")
            code,errors = check()
            attempts.append([choice,errors])
        assert not errors and code==0
        assert git("diff","--name-only").strip()=="price.py"
        diff = git("diff","--","price.py")
        assert diff and git("status","--porcelain","--untracked-files=no").strip()=="M price.py"
        (out/"D5.diff").write_text(diff)
        return dict(baseline_failures=baseline,attempts=attempts,tests_passed=4,
                    candidate_count=len(OPTIONS),decision="ready_for_human_review")
