"""python -m local : writes reports/, assets/parts.png and web/data.json"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import yaml

from .model import RULES, average, by_rule, future, gain

ROOT = Path(__file__).resolve().parents[2]
NAMES = {"dear": "Dearest part first", "easy": "Cheapest mould first", "bulky": "Biggest part first", "pay": "Best payback, then stop"}
FREIGHT = {"low": 0.5, "usual": 1, "high": 3}


def main() -> None:
    c = yaml.safe_load((ROOT / "config.yml").read_text())
    table, order = {}, {}
    for q, x in FREIGHT.items():
        k = {**c, "freight": c["freight"] * x}
        for r in RULES:
            table[f"{r}-{q}"] = average(k, r, range(1, c["runs"] + 1))
            order[f"{r}-{q}"] = by_rule(k, future(k, None), r)["order"]
            print(f"{q:6}{NAMES[r]:26}", {a: round(b, 1) for a, b in table[f"{r}-{q}"].items()}, order[f"{r}-{q}"])
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "assets").mkdir(exist_ok=True)
    (ROOT / "reports/results.json").write_text(json.dumps({"table": table, "order": order}, indent=1))
    (ROOT / "web/data.json").write_text(json.dumps({"config": c, "table": table, "freight": FREIGHT}))
    ps = c["parts"]
    ks = sorted(ps, key=lambda k: gain(c, ["assembly"], k))
    fig, ax = plt.subplots(figsize=(8.8, 4.4))
    y = range(len(ks))
    ax.barh([i + 0.2 for i in y], [ps[k]["buy"] for k in ks], height=0.36, color="#b9b3c9", label="What the part costs today")
    ax.barh([i - 0.2 for i in y], [gain(c, ["assembly"], k) for k in ks], height=0.36, color="#d9482b", label="What is saved by making it here")
    ax.set_yticks(list(y), [ps[k]["name"] for k in ks])
    ax.set_xlabel("Rupees for one air fryer")
    ax.set_title("The dearest part saves almost nothing, the biggest one saves most", loc="left")
    ax.legend(frameon=False, loc="lower right")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(ROOT / "assets/parts.png", dpi=130)


if __name__ == "__main__":
    main()
