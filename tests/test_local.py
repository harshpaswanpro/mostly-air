import json
import subprocess
from pathlib import Path

import pytest
import yaml

from local.model import RULES, average, by_rule, future, gain, unit

ROOT = Path(__file__).resolve().parents[1]
C = yaml.safe_load((ROOT / "config.yml").read_text())
PLAN = future(C, None)


def test_the_dearest_part_saves_little():
    g = {k: gain(C, ["assembly"], k) for k in C["parts"]}
    assert max(C["parts"], key=lambda k: C["parts"][k]["buy"]) == "board"
    assert g["board"] < 0.1 * g["shell"]
    assert max(g, key=g.get) == "shell"


def test_payback_earns_most_and_dearest_first_earns_less():
    r = {k: average(C, k, range(1, 101))["money"] for k in RULES}
    assert max(r, key=r.get) == "pay"
    assert r["pay"] > 1.2 * r["dear"]


def test_payback_leaves_some_parts_imported():
    left = set(C["parts"]) - set(by_rule(C, PLAN, "pay")["order"])
    assert {"board", "motor"} <= left


def test_a_whole_air_fryer_needs_the_most_space():
    a = [unit(C, PLAN, h)["litres"] for h in ([], ["assembly"], ["assembly", "shell"], ["assembly", *C["parts"]])]
    assert a[0] > a[1] > a[2] > a[3] == 0


def test_never_more_teams_than_there_are():
    for r in RULES:
        x = by_rule(C, future(C, 5), r)
        assert len(set(x["order"])) == len(x["order"])


def test_web_page_gives_the_same_two_years():
    js = """import{future,byRule,RULES}from'./web/model.js';const c=JSON.parse(process.argv[1]);
    console.log(JSON.stringify(RULES.map(r=>[null,2,3,77].map(s=>{const x=byRule(c,future(c,s),r);return[x.money,x.litres,x.cost,x.order.join()]}))))"""
    got = json.loads(subprocess.run(["node", "--input-type=module", "-e", js, json.dumps(C)],
                                    cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    for r, row in zip(RULES, got):
        for s, v in zip((None, 2, 3, 77), row):
            x = by_rule(C, future(C, s), r)
            assert v[:3] == pytest.approx([x["money"], x["litres"], x["cost"]], rel=1e-9)
            assert v[3] == ",".join(x["order"])
