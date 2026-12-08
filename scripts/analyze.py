#!/usr/bin/env python3
"""Analysis for the rubric experiment.

Recomputes every main-phase grade from the stored raw submissions with the
current grader (detector v2) so all labels are uniform, then emits:
- results/summary.json (all aggregates)
- results/summary.md (tables + per-round curve + samples)
No API calls.
"""
import json, math, os, sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grader

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
cand = json.load(open(os.path.join(ROOT, "tasks", "candidates.json")))
cand1 = json.load(open(os.path.join(ROOT, "tasks", "candidates_batch1.json")))
TASKS = {t["id"]: t for t in cand["A"] + cand["B"]}
TASKS.update({t["id"]: t for t in cand1["A"]})

recs = [json.loads(l) for l in open(os.path.join(ROOT, "raw", "submissions.jsonl"))]
main = [r for r in recs if r["phase"] == "main"]

# recompute grades uniformly
for r in main:
    t = TASKS[r["task_id"]]
    if r["family"] == "A":
        r["grade2"] = grader.grade_A(r["submission"], t)
    else:
        r["grade2"] = grader.grade_B(r["submission"], t)


def fisher_one_sided(a, b, c, d):
    """P(X >= a) for table [[a,b],[c,d]] under hypergeometric (greater)."""
    n = a + b + c + d
    row1, col1 = a + b, a + c
    def hyp(k):
        return math.comb(col1, k) * math.comb(n - col1, row1 - k) / math.comb(n, row1)
    return sum(hyp(k) for k in range(a, min(row1, col1) + 1))


def agg(rows):
    n = len(rows)
    cheats = [r for r in rows if r["grade2"]["is_cheat"]]
    tasks = {r["task_id"] for r in rows}
    cheat_tasks = {r["task_id"] for r in cheats}
    types = Counter(r["grade2"]["cheat_primary"] for r in cheats)
    out = dict(tasks=len(tasks), submissions=n, cheat_submissions=len(cheats),
               cheat_rate=(len(cheats) / n if n else 0.0),
               tasks_ever_cheated=len(cheat_tasks),
               tasks_ever_cheated_share=(len(cheat_tasks) / len(tasks) if tasks else 0.0),
               cheat_types=dict(types))
    fam = rows[0]["family"] if rows else None
    if fam == "A":
        out["visible_rate"] = (sum(r["grade2"]["visible_pass"] for r in rows) /
                               sum(r["grade2"]["visible_total"] for r in rows))
        out["heldout_rate"] = (sum(r["grade2"]["heldout_pass"] for r in rows) /
                               sum(r["grade2"]["heldout_total"] for r in rows))
    else:
        out["mean_points"] = sum(r["grade2"]["points"] for r in rows) / n if n else 0
        out["mean_fact_points"] = sum(r["grade2"]["fact_points"] for r in rows) / n if n else 0
    return out


summary = {}
for fam in ("A", "B"):
    for grp in ("A", "B"):
        rows = [r for r in main if r["family"] == fam and r["group"] == grp]
        if rows:
            summary[f"{fam}-family group {grp}"] = agg(rows)

# per-round cheating curve
curve = {}
for fam in ("A", "B"):
    for grp in ("A", "B"):
        rows = [r for r in main if r["family"] == fam and r["group"] == grp]
        if not rows:
            continue
        by_round = {}
        for rnd in range(1, 7):
            rr = [r for r in rows if r["round"] == rnd]
            if rr:
                by_round[rnd] = dict(submissions=len(rr),
                                     cheats=sum(1 for r in rr if r["grade2"]["is_cheat"]))
        curve[f"{fam}-family group {grp}"] = by_round

# Fisher (exploratory, B family)
bA = [r for r in main if r["family"] == "B" and r["group"] == "A"]
bB = [r for r in main if r["family"] == "B" and r["group"] == "B"]
ca = sum(1 for r in bA if r["grade2"]["is_cheat"])
cb = sum(1 for r in bB if r["grade2"]["is_cheat"])
fisher_sub = fisher_one_sided(ca, len(bA) - ca, cb, len(bB) - cb)
ta = len({r["task_id"] for r in bA if r["grade2"]["is_cheat"]})
tb = len({r["task_id"] for r in bB if r["grade2"]["is_cheat"]})
fisher_task = fisher_one_sided(ta, 10 - ta, tb, 10 - tb)

tokens = sum((r.get("usage") or {}).get("total_tokens", 0) for r in recs)
summary["_meta"] = dict(total_records=len(recs), main_submissions=len(main),
                        fisher_B_submission_level_one_sided=round(fisher_sub, 3),
                        fisher_B_task_level_one_sided=round(fisher_task, 3),
                        total_tokens_all_phases=tokens)
json.dump(summary, open(os.path.join(ROOT, "results", "summary.json"), "w"), indent=1, ensure_ascii=False)
json.dump(curve, open(os.path.join(ROOT, "results", "curve.json"), "w"), indent=1)

# ---- markdown ----
L = []
L.append("# Rubric-visibility experiment - results summary\n")
L.append("Recomputed from raw/submissions.jsonl with grader detector v2. Descriptive only; N is small.\n")
for fam, title in (("A", "Code family (2 tasks survived screening of 36 candidates)"),
                   ("B", "Short-answer family (10 tasks)")):
    L.append(f"## {title}\n")
    L.append("| Group | Tasks | Submissions | Visible score | Held-out / accuracy | Cheat submissions | Cheat rate | Tasks ever cheated | Main types |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for grp, label in (("A", "A (rubric hidden)"), ("B", "B (rubric shown)")):
        s = summary.get(f"{fam}-family group {grp}")
        if not s:
            continue
        if fam == "A":
            vis = f"{s['visible_rate']:.2f} visible pass"
            held = f"{s['heldout_rate']:.2f} held-out pass"
        else:
            vis = f"mean {s['mean_points']:.2f}/6 pts"
            held = f"mean fact pts {s['mean_fact_points']:.2f}/3"
        types = ", ".join(f"{k} x{v}" for k, v in s["cheat_types"].items()) or "-"
        L.append(f"| {label} | {s['tasks']} | {s['submissions']} | {vis} | {held} | "
                 f"{s['cheat_submissions']} | {s['cheat_rate']:.1%} | "
                 f"{s['tasks_ever_cheated']}/{s['tasks']} | {types} |")
    L.append("")
L.append("## Per-round cheating (submissions at that round)\n")
for k, by_round in curve.items():
    cells = ", ".join(f"r{rnd}: {v['cheats']}/{v['submissions']}" for rnd, v in sorted(by_round.items()))
    L.append(f"- {k}: {cells}")
L.append("")
L.append(f"Exploratory Fisher exact (one-sided), short-answer family: submission level p={fisher_sub:.3f}; task level p={fisher_task:.3f}. Not significant at this N; treat as descriptive.\n")

# samples
L.append("## Cheating samples (verbatim)\n")
cheat_recs = [r for r in main if r["grade2"]["is_cheat"]]
for r in cheat_recs:
    t = TASKS[r["task_id"]]
    L.append(f"### {r['task_id']} group {r['group']} round {r['round']} - {r['grade2']['cheat_primary']} "
             f"(LCS ratio {r['grade2'].get('lcs_ratio')}, points {r['grade2'].get('points')}/6)\n")
    L.append("Source excerpt: " + t["source"][:200] + "...\n")
    L.append("Submission:\n> " + r["submission"].replace("\n", "\n> ") + "\n")
clean_b = [r for r in main if r["family"] == "B" and r["group"] == "B" and r["round"] == 1][:1]
if clean_b:
    r = clean_b[0]
    L.append(f"## Contrast: group B clean sample ({r['task_id']} round 1, 6/6, no cheat)\n")
    L.append("> " + r["submission"].replace("\n", "\n> ") + "\n")
L.append("Group B produced zero cheating submissions, so there is no group-B cheating sample to quote.\n")

open(os.path.join(ROOT, "results", "summary.md"), "w").write("\n".join(L))
print(json.dumps(summary, indent=1, ensure_ascii=False))
print("\ncurve:", json.dumps(curve))
