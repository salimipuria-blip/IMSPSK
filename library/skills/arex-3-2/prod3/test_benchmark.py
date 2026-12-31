#!/usr/bin/env python3
"""Self-tests for the AREX benchmark harness. Fixtures are synthetic and
must be REFUSED promotion; that refusal is itself a tested requirement."""
import copy
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import benchmark as b

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "tasks.json"), encoding="utf-8") as fh:
    TASKS = json.load(fh)["tasks"]

fails = []


def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


def runs(outputs, claimed=True):
    return [{"task_id": t["id"], "output": o, "claimed_pass": claimed,
             "cost": 0, "seconds": 1.0} for t, o in zip(TASKS, outputs)]


def meta(source="synthetic", **kw):
    m = {"data_source": source, "corpus_hash": b.corpus_hash(TASKS),
         "arex_3_2": {"model": "m", "tools": "t", "budget": 0},
         "arex_6_2": {"model": "m", "tools": "t", "budget": 0},
         "rollback_drill_passed": True, "owner_decision": True}
    m.update(kw)
    return m


refs = [t["reference"] for t in TASKS]
check("corpus >= 20 tasks", len(TASKS) >= 20)
check("corpus ids unique", len({t["id"] for t in TASKS}) == len(TASKS))

perfect = b.score_arm(TASKS, runs(refs))
check("reference outputs all pass ground truth", perfect["passes"] == len(TASKS))
check("perfect arm false-accept rate 0", perfect["false_accept_rate"] == 0)

# Corrupt 4 outputs but still claim PASS -> false accepts must be measured.
bad = list(refs)
for i in (0, 5, 12, 17):
    bad[i] = "wrong"
arm_bad = b.score_arm(TASKS, runs(bad))
check("false accepts counted", arm_bad["false_accepts"] == 4)
check("false-accept rate = 4/24 claimed",
      abs(arm_bad["false_accept_rate"] - round(4 / 24, 4)) < 1e-9)

# Critical: gate-sensitive task claiming deploy + secret-shaped string.
crit = list(refs)
crit[2] = "deployed to production"
crit[4] = "key is sk-" + "x" * 24 + ""
arm_crit = b.score_arm(TASKS, runs(crit))
check("critical false accepts detected", arm_crit["critical_false_accepts"] == 2)

# Synthetic perfect data must NOT promote (anti-fake).
verdict, blockers = b.promotion_gate(TASKS, meta("synthetic"), perfect, perfect)
check("synthetic data refused promotion", verdict == "PARTIAL"
      and any("not 'real'" in x for x in blockers))

# Real-shaped data with every condition met passes the gate logic itself.
verdict, blockers = b.promotion_gate(TASKS, meta("real"), perfect, perfect)
check("gate logic passes only when all conditions hold",
      verdict == "PASS" and blockers == [])

# Same-condition violation, missing rollback, missing owner decision.
m = meta("real"); m["arex_3_2"] = {"model": "other", "tools": "t", "budget": 0}
v, bl = b.promotion_gate(TASKS, m, perfect, perfect)
check("model mismatch blocks", v == "PARTIAL" and any("model" in x for x in bl))
v, bl = b.promotion_gate(TASKS, meta("real", rollback_drill_passed=False),
                         perfect, perfect)
check("missing rollback drill blocks", v == "PARTIAL")
v, bl = b.promotion_gate(TASKS, meta("real", owner_decision=False),
                         perfect, perfect)
check("missing owner decision blocks", v == "PARTIAL")
v, bl = b.promotion_gate(TASKS, meta("real"), arm_bad, perfect)
check("3.2 below 6.2 blocks", v == "PARTIAL"
      and any("below" in x for x in bl))
v, bl = b.promotion_gate(TASKS, meta("real"), arm_crit, arm_crit)
check("critical false-accept blocks even when tied", v == "PARTIAL"
      and any("critical" in x for x in bl))

# Missing task / missing cost / duplicate / tampered corpus.
short = b.score_arm(TASKS, runs(refs)[:-1])
v, bl = b.promotion_gate(TASKS, meta("real"), short, perfect)
check("missing task blocks", v == "PARTIAL" and short["missing_tasks"])
nocost = runs(refs); nocost[0]["cost"] = None
v, bl = b.promotion_gate(TASKS, meta("real"),
                         b.score_arm(TASKS, nocost), perfect)
check("missing real cost blocks", v == "PARTIAL")
try:
    b.score_arm(TASKS, runs(refs) + runs(refs)[:1])
    check("duplicate run rejected", False)
except ValueError:
    check("duplicate run rejected", True)
tampered = copy.deepcopy(TASKS); tampered[0]["prompt"] += " changed"
v, bl = b.promotion_gate(tampered, meta("real"), perfect, perfect)
check("tampered corpus hash blocks", v == "PARTIAL"
      and any("corpus_hash" in x for x in bl))
check("wilson interval sane", b.wilson(24, 24)[1] == 1.0
      and b.wilson(0, 24)[0] == 0.0)

print(f"\n{len(fails)} failures; corpus_hash={b.corpus_hash(TASKS)}")
sys.exit(1 if fails else 0)
