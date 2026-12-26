"""Two teams, 24 months. Each part that is made in India saves duty and container space, but needs a mould and time."""

from __future__ import annotations

import math

import numpy as np

RULES = ["dear", "easy", "bulky", "pay"]


class Luck:
    """The same small random generator as in web/model.js."""

    def __init__(self, seed: int):
        self.s = (seed * 2654435761) & 0xFFFFFFFF

    def u(self) -> float:
        self.s = (self.s + 0x6D2B79F5) & 0xFFFFFFFF
        t = self.s
        t = ((t ^ (t >> 15)) * (t | 1)) & 0xFFFFFFFF
        t = (t ^ (t + ((t ^ (t >> 7)) * (t | 61) & 0xFFFFFFFF))) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296

    def n(self) -> float:
        a, b = self.u(), self.u()
        return math.sqrt(-2 * math.log(1 - a)) * math.cos(2 * math.pi * b)


def future(c: dict, seed: int | None) -> dict:
    """One possible course of things. seed=None is the plan: everything goes as expected."""
    s = c["spread"]
    r = Luck(seed) if seed is not None else None
    n = (lambda k: math.exp(s[k] * r.n() - s[k] ** 2 / 2)) if r else (lambda k: 1.0)
    f = {"freight": n("freight"), "demand": n("demand"), "local": {}, "late": {}}
    for p in ["assembly", *c["parts"]]:
        f["local"][p] = n("local")
        f["late"][p] = int(r.u() < s["delay"]) if r else 0
    return f


def unit(c: dict, f: dict, here: list[str]) -> dict:
    """Cost and container space of one air fryer when the parts in `here` are local."""
    rate = c["freight"] * f["freight"]
    if "assembly" not in here:
        w = c["whole"]
        return {"cost": w["price"] * (1 + w["duty"]) + w["litres"] * rate, "litres": w["litres"], "share": 0.0}
    cost, space = c["assembly"]["local"] * f["local"]["assembly"], 0.0
    made = cost
    for k, p in c["parts"].items():
        if k in here:
            cost += p["local"] * f["local"][k]
            made += p["local"] * f["local"][k]
        else:
            cost += p["buy"] * (1 + c["duty"])
            space += p["litres"] * c["gap"]
    cost += space * rate
    return {"cost": cost, "litres": space, "share": made / cost}


def gain(c: dict, here: list[str], k: str) -> float:
    """Expected saving on one unit from making part k here as well."""
    f = future(c, None)
    return unit(c, f, here)["cost"] - unit(c, f, [*here, k])["cost"]


def choose(c: dict, rule: str, here: list[str], open_: list[str], left: int) -> str | None:
    p = c["parts"]
    if rule == "dear":
        return max(open_, key=lambda k: p[k]["buy"])
    if rule == "easy":
        return min(open_, key=lambda k: (p[k]["tool"], p[k]["months"]))
    if rule == "bulky":
        return max(open_, key=lambda k: p[k]["litres"])
    # money that each part still brings before the end, for each month of a team
    worth = {k: (gain(c, here, k) * c["month"] * max(0, left - p[k]["months"]) / 1e5 - p[k]["tool"]) / p[k]["months"] for k in open_}
    best = max(worth, key=worth.get)
    return best if worth[best] > 0 else None


def play(c: dict, f: dict, pick) -> dict:
    """pick(here, open, months left) -> part or None. Money is in lakh rupees."""
    first = unit(c, f, [])
    here, busy, open_, rows = [], [["assembly", c["assembly"]["months"] + f["late"]["assembly"]]], list(c["parts"]), []
    made = {}
    money, order, stop = -c["assembly"]["tool"] * 1.0, [], False
    for m in range(c["months"]):
        for b in [b for b in busy if b[1] <= m]:
            busy.remove(b)
            here.append(b[0])
            made[b[0]] = m
        while "assembly" in here and len(busy) < c["teams"] and open_ and not stop:
            k = pick([*here, *(b[0] for b in busy)], open_, c["months"] - m)
            if k is None:
                stop = True
                break
            open_.remove(k)
            order.append(k)
            money -= c["parts"][k]["tool"]
            busy.append([k, m + c["parts"][k]["months"] + f["late"][k]])
        u = unit(c, f, here)
        new = sum(1 for k, t in made.items() if m - t < 3)
        money += (first["cost"] - u["cost"] - c["bad"] * new) * c["month"] * f["demand"] / 1e5
        rows.append({"m": m, "money": money, "litres": u["litres"], "share": u["share"], "cost": u["cost"], "here": list(here)})
    return {"money": money, "order": order, "rows": rows, "litres": rows[-1]["litres"], "share": rows[-1]["share"], "cost": rows[-1]["cost"]}


def by_rule(c: dict, f: dict, rule: str) -> dict:
    return play(c, f, lambda here, open_, left: choose(c, rule, here, open_, left))


def average(c: dict, rule: str, seeds: range) -> dict:
    r = [by_rule(c, future(c, s), rule) for s in seeds]
    m = np.array([x["money"] for x in r])
    return {"money": float(m.mean()), "low": float(np.quantile(m, 0.1)), "litres": float(np.mean([x["litres"] for x in r])),
            "share": 100 * float(np.mean([x["share"] for x in r])), "cost": float(np.mean([x["cost"] for x in r]))}
