"""Supplied runs, logs and reference states of AE-404, written by the course's harness with the
scripted stand-in model (fixed seeds). Called by prepare_data.py; synthetic throughout."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

LABS = Path(__file__).resolve().parent
DATA = LABS / "data"
REF = DATA / "reference"


def dump(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def text(path: Path, s: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(s, encoding="utf-8", newline="\n")


def jsonl(path: Path, rows) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")


# ------------------------------------------------------------------------------------------- Day 1
def day1(N) -> None:
    B1 = N.task("B1")
    # Lab 1.1 and 1.2 safety nets: the reference runs of the solutions (same seeds as the labs)
    rows = [N.run_harness(B1, N.get_model("A", trial=k), (), trial=k).row() for k in range(3)]
    dump(REF / "d1_1_single_runs.json", rows)
    rows = [N.run_harness(B1, N.get_model("A", trial=k), ("criteria", "evaluator", "reset"), trial=k).row()
            for k in range(3)]
    dump(REF / "d1_2_role_runs.json", rows)
    # Lab 1.2: a criteria file to read in step 1 (written by the stand-in planner)
    m = N.get_model("A", trial=0)
    reply = m.complete("planner", N.planner_prompt(B1["functions"]), key="B1|plan")
    dump(DATA / "runs" / "B1_criteria.json", json.loads(N.extract_block(reply, "json")))

    # Lab 1.3: five runs whose evaluator used a lenient rubric
    out = DATA / "runs" / "evaluator"
    if out.exists():
        shutil.rmtree(out)
    text(out / "rubric.md", "# The evaluator's rubric (as supplied)\n\n" + N.LENIENT_RUBRIC + "\n")
    wanted = ["excused", "fail", "excused", "clean", "excused"]
    picked, seen = [], set()
    for k in range(200):
        for t in N.tasks():
            if len(picked) == len(wanted) or t["id"] in seen:
                continue
            rd = out / "_tmp"
            r = N.run_harness(t, N.get_model("A", trial=k, seed=1303), ("criteria", "reset"), run_dir=rd, trial=k)
            code = (rd / "service.py").read_text(encoding="utf-8")
            crit = json.loads((rd / "criteria.json").read_text(encoding="utf-8"))
            findings = N.run_checks(code, crit)
            ev = N.get_model("A", trial=k, seed=1303)
            reply = ev.complete("evaluator", N.evaluator_prompt(N.LENIENT_RUBRIC, findings, t["functions"]), key="verdict")
            verdict = json.loads(N.extract_block(reply, "json"))
            accepted = N.score(code, t["functions"])["accepted"]
            kind = (("clean" if not accepted else "clean-accepted") if not findings
                    else "excused" if verdict["verdict"] == "PASS" else "fail")
            if kind == wanted[len(picked)]:
                name = f"R{len(picked) + 1}"
                d = out / name
                d.mkdir(parents=True)
                for f in ("service.py", "criteria.json", "plan.md"):
                    shutil.copy(rd / f, d / f)
                dump(d / "findings.json", findings)
                dump(d / "verdict.json", verdict)
                dump(d / "task.json", t)
                picked.append({"run": name, "task": t["id"], "trial": k, "kind": kind,
                               "findings": len(findings), "excused": len(verdict["excused"])})
                seen.add(t["id"])
            shutil.rmtree(rd)
    assert len(picked) == len(wanted), picked
    dump(REF / "d1_3_runs.json", picked)

    # Lab 1.4: 72 run logs, two designs on the 12-task suite, three trials, stand-in A
    rows = N.run_matrix({"single": (), "role-separated": ("criteria", "evaluator", "reset")}, N.tasks(), 3,
                        profile="A", seed=1404)
    for r in rows:
        r.pop("run_dir", None)
        r["functions"] = r.pop("of")
    jsonl(DATA / "logs" / "day1_runs.jsonl", rows)
    print("day1: B1 reference runs, five evaluator runs", [p["kind"] for p in picked], f", {len(rows)} run logs")


def main(N) -> None:
    import prepare_days

    day1(N)
    prepare_days.day2(N)
    for name in ("day3", "day4"):
        if hasattr(prepare_days, name):
            getattr(prepare_days, name)(N)
