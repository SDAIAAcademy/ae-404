# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 1.2 · Add a planner and a stop rule on criteria
#
# Day 1 · Session 2 (Planner, generator and evaluator) · 25 min.
#
# You split Nassakh into three roles that talk only through files in a run directory. The **planner** writes the
# completion criteria before any code exists; the **generator** writes one function at a time; the **evaluator** runs
# the criteria in code and sends failures back. The run stops when the criteria are met, never because the generator
# says so. Then you compare three trials with the single-agent runs of Lab 1.1.
#
# **Reference state.** Task B1, the planner's criteria file `data/runs/B1_criteria.json` (step 1), and the single-agent
# results `data/reference/d1_1_single_runs.json` (step 4). Nothing from Lab 1.1 itself.
#
# **Tasks**
# - [ ] 1 · Read the planner's criteria file (4')
# - [ ] 2 · Write the stop rule on criteria (5')
# - [ ] 3 · Write the role-separated loop that exchanges files (9')
# - [ ] 4 · Run three trials and compare with Lab 1.1 (5')
# - [ ] 5 · Read one run directory end to end (2')
# - [ ] ✱ Stretch · Count the "Must also" lines the planner left out and add their checks by hand
#
# AI policy: an assistant may explain a trace or a library call; it does not write the harness code for you.

# %%
import os, sys, subprocess
from pathlib import Path

IN_COLAB = "google.colab" in sys.modules
if IN_COLAB:
    REPO_URL = "https://github.com/SDAIAAcademy/ae-404.git"
    if not Path("/content/harness-engineering").exists():
        subprocess.run(["git", "clone", "-q", REPO_URL, "/content/harness-engineering"], check=True)
    os.chdir("/content/harness-engineering/labs")
else:
    while not Path("_tools").exists() and Path.cwd() != Path.cwd().parent:
        os.chdir("..")  # solutions/ notebooks run from labs/
sys.path.insert(0, os.getcwd())

import json
import pandas as pd
import nassakh as N

B1 = N.task("B1")
FNS = B1["functions"]

# %% [markdown]
# ## 1 · Read the planner's criteria file (4')
#
# The planner read the specification and wrote one check per example and per "Must also" line it chose to cover:
# arguments and the expected result. The generator and the evaluator agree on this file **before** any code exists.
# Count the checks per function, and find the functions whose "Must also" line has no check.

# %%
criteria = N.read_json(N.DATA / "runs" / "B1_criteria.json")
per_fn = pd.Series([c["fn"] for c in criteria]).value_counts().reindex(FNS).fillna(0).astype(int)
print(len(criteria), "checks\n", per_fn.to_string())
uncovered = [fn for fn in FNS if not any(c["fn"] == fn and c["why"] != "example in the specification" for c in criteria)]
print("no edge check for:", uncovered)

# %% [markdown]
# ## 2 · Write the stop rule (5')
#
# ✏️ **Exercise** · `criteria_met(code, checks)` is True only when every function the checks name is defined in
# `code` and `N.run_checks(code, checks)` returns no finding. This, not the generator's opinion, ends a run.

# %%
def criteria_met(code: str, checks: list[dict]) -> bool:
    # BEGIN SOLUTION
    needed = {c["fn"] for c in checks}
    return needed <= set(N.defined_functions(code)) and not N.run_checks(code, checks)
    # END SOLUTION


# %%
good = "\n".join(N.fn_spec(f)["good"] for f in FNS)
try:
    ok_good, ok_empty = criteria_met(good, criteria), criteria_met("", criteria)
except NotImplementedError:
    ok_good, ok_empty = True, False
N.check(ok_good and not ok_empty, "the reference code meets the criteria; an empty module does not")

# %% [markdown]
# ## 3 · The role-separated loop (9')
#
# ✏️ **Exercise** · Complete `role_loop`. The pieces are in `nassakh`:
#
# | Role | Prompt | What it writes in the run directory |
# |---|---|---|
# | planner | `N.planner_prompt(FNS)`; criteria from `N.extract_block(reply, "json")` | `plan.md`, `criteria.json` |
# | generator | `N.generator_prompt(FNS, fn=fn, checks=..., code=..., feedback=..., handoff=...)`; code from `N.extract_block(reply, "python")` and `N.upsert_function` | `service.py` |
# | evaluator | `N.run_checks(code, checks_of_fn)`; `N.format_findings` for the feedback | `verdicts/NN.json` |
#
# After each function write a short hand-off file `handoff/NN.md` (what is done, what is next): the next generator
# call gets it in place of the history. Allow two fix rounds per function. Stop with `criteria_met`.

# %%
def role_loop(task: dict, model, run_dir: Path, max_fix: int = 2) -> dict:
    fns = task["functions"]
    run_dir.mkdir(parents=True, exist_ok=True)
    # BEGIN SOLUTION
    reply = model.complete("planner", N.planner_prompt(fns), key=f"{task['id']}|plan")
    checks = json.loads(N.extract_block(reply, "json") or "[]")
    (run_dir / "plan.md").write_text(reply.split("```")[0], encoding="utf-8")
    N.write_json(run_dir / "criteria.json", checks)
    code, handoff, step = "", "", 0
    for i, fn in enumerate(fns):
        mine = [c for c in checks if c["fn"] == fn]
        feedback = ""
        for attempt in range(1 + max_fix):
            step += 1
            prompt = N.generator_prompt(fns, fn=fn, checks=mine, code=code, feedback=feedback, handoff=handoff)
            block = N.extract_block(model.complete("generator", prompt, key=f"{task['id']}|{i}|{attempt}"), "python")
            if block:
                code = N.upsert_function(code, block)
            findings = N.run_checks(code, mine)
            N.write_json(run_dir / "verdicts" / f"{step:02d}.json",
                         {"fn": fn, "verdict": "FAIL" if findings else "PASS", "findings": findings})
            if not findings:
                break
            feedback = N.format_findings(findings)
        done = N.defined_functions(code)
        handoff = f"{len(done)} of {len(fns)} written: {', '.join(done)}. Next: {fns[i + 1] if i + 1 < len(fns) else 'none'}."
        (run_dir / "handoff").mkdir(exist_ok=True)
        (run_dir / "handoff" / f"{i + 1:02d}.md").write_text(handoff + "\n", encoding="utf-8")
        if criteria_met(code, checks):
            break
    # END SOLUTION
    (run_dir / "service.py").write_text(code, encoding="utf-8")
    sc = N.score(code, fns)
    N.write_json(run_dir / "score.json", sc)
    return {"criteria_met": criteria_met(code, checks), "written": len(N.defined_functions(code)),
            "passed": sc["passed"], "of": sc["of"], "accepted": sc["accepted"], "checks": len(checks),
            "calls": model.ledger.calls, "tokens": model.ledger.tokens, "minutes": N.minutes(model.ledger.seconds)}


# %% [markdown]
# ## 4 · Three trials, compared with Lab 1.1 (5')
#
# Run `role_loop` for trials 0 to 2 (`N.get_model("A", trial=k)`), each in `N.lab_dir(f"D1_2/trial{k}")`.

# %%
TRIALS = N.pick(3, 2)
try:
    rows = [role_loop(B1, N.get_model("A", trial=k), N.lab_dir(f"D1_2/trial{k}")) for k in range(TRIALS)]
    roles = pd.DataFrame(rows)
except NotImplementedError:
    r = pd.DataFrame(N.reference("d1_2_role_runs"))
    roles = pd.DataFrame({"written": r.written, "passed": r.passed, "of": r.of, "accepted": r.accepted,
                          "calls": r.calls, "tokens": r.tokens, "minutes": (r.seconds / 60).round(1)})
single = pd.DataFrame(N.reference("d1_1_single_runs"))
single["minutes"] = (single.seconds / 60).round(1)
print("role-separated\n", roles.to_string())
print("single agent (Lab 1.1)\n", single[["written", "passed", "of", "accepted", "calls", "tokens", "minutes"]].to_string())
N.check(roles.written.min() == 12, "every role-separated run wrote all twelve functions", model=True)
N.check(roles.passed.mean() > single.passed.mean(), "role separation passes more hidden tests than the single loop",
        model=True)

# %% [markdown]
# 🔍 **Look at** the cost. How many more calls and tokens did the role-separated runs spend, and how many more
# functions passed? Is every run accepted? If not, which functions failed, and did the criteria check them?

# %%
if (N.ARTIFACTS / "D1_2" / "trial0" / "score.json").exists():
    sc = N.read_json(N.ARTIFACTS / "D1_2" / "trial0" / "score.json")
    crit = N.read_json(N.ARTIFACTS / "D1_2" / "trial0" / "criteria.json")
    for fn, ok in sc["functions"].items():
        if not ok:
            print("failed hidden tests:", fn, "| checks on it:", [c["why"] for c in crit if c["fn"] == fn])

# %% [markdown]
# ## 5 · Read one run directory end to end (2')
#
# Open `artifacts/D1_2/trial0/`: `plan.md`, `criteria.json`, the hand-offs in order, one failing verdict and the fix
# that followed it. This directory is the evidence the course asks for on this outcome.

# %%
d = N.ARTIFACTS / "D1_2" / "trial0"
if d.exists():
    print(sorted(str(p.relative_to(d)) for p in d.rglob("*") if p.is_file())[:12])

# %% [markdown]
# ## ✱ Stretch · Missing edge checks
#
# Add a check by hand for every "Must also" line the planner skipped (the expected value comes from the specification,
# here `N.expected`), and rerun one trial. Did acceptance change?

# %%
try:
    # BEGIN SOLUTION
    extra = []
    for fn in FNS:
        for e in N.fn_spec(fn)["edges"]:
            if not any(c["fn"] == fn and c["args"] == e["args"] for c in criteria):
                extra.append({"id": f"X{len(extra) + 1:02d}", "fn": fn, "args": e["args"], "expect": N.expected(fn, e["args"]),
                              "why": e["note"]})
    print(len(extra), "checks added by hand")
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## Checkpoint
#
# 1. Who decides that a run is finished in this loop, and who decided in Lab 1.1?
#    <details><summary>Answer</summary>Here the criteria file, checked in code; in Lab 1.1 the generator's own
#    "STATUS: done".</details>
# 2. Why write the criteria before the first line of code?
#    <details><summary>Answer</summary>So that "done" is agreed while nobody has work to defend: criteria written after
#    the code tend to describe the code.</details>
# 3. A function passed every check and failed the hidden tests. What does that say about the criteria?
#    <details><summary>Answer</summary>They did not cover the case: usually a "Must also" line the planner left out.</details>
#
# **Carry forward.** The run directory layout is the one the capstone repository must contain.
