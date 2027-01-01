"""A bounded patch agent. Try a validated expression, then explicit repair alternatives."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
from xml.etree import ElementTree
from decide import choose
from models import complete
from bounded_edit import expression
import json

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
        schema = {"type":"object","required":["formula"],"additionalProperties":False,
                  "properties":{"formula":{"type":"string","maxLength":160}}}
        raw,usage = complete(
            "Repair total. Return only the arithmetic expression in JSON formula, without return. "
            "Allowed names qty, price, discount. Allowed operators + - * // and parentheses. "
            "Calculate quantity times price times (100 minus discount), add 50 then integer-divide "
            "the entire sum by 100. Round once, not per unit. /no_think",
            {"bug":SOURCE,"failures":errors},schema)
        try:
            generated = expression(json.loads(raw)["formula"])
        except (KeyError,ValueError,TypeError):
            generated = None
        if generated:
            src.write_text("def total(qty, price, discount):\n    return "+generated+"\n")
            code,errors = check()
            attempts.append(["generated",errors])
        else:
            attempts.append(["rejected_expression",errors])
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
        # Post-selection check using a different implementation of rounding.
        grid = execute(sys.executable,"-B","-c","""
from decimal import Decimal, ROUND_HALF_UP
from price import total
checked = 0
for qty in range(1,26):
    for price in range(97,107):
        for pct in (0,10,33,50,80):
            correct = (Decimal(qty*price)*(100-pct)/100).quantize(Decimal(1),rounding=ROUND_HALF_UP)
            if total(qty,price,pct)!=correct:
                raise ValueError((qty,price,pct))
            checked+=1
print(checked)
""")
        assert grid.returncode==0 and grid.stdout.strip()=="1250",grid.stderr
        return dict(baseline_failures=baseline,attempts=attempts,tests_passed=4,grid_passed=int(grid.stdout),
                    generated=generated,model_usage=usage,fallback_count=len(OPTIONS)-len(remaining),decision="ready_for_human_review")
