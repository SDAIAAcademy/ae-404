# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 1.3 · Find the bugs a rubric excused
#
# Day 1 · Session 3 (Evaluators that hold the line) · 25 min.
#
# Five Nassakh runs were graded by an evaluator whose rubric says minor issues may pass. Each run directory holds the
# artefact, the criteria, the evaluator's findings and its verdict. You find the findings the verdict excused, confirm
# with the hidden tests whether they were real bugs, and replace the rubric with rules that cannot excuse a failed check.
#
# **Reference state.** `data/runs/evaluator/R1` to `R5` and `data/runs/evaluator/rubric.md`. Nothing from another lab.
#
# **Tasks**
# - [ ] 1 · Load the five runs and the rubric (3')
# - [ ] 2 · List the findings each verdict excused (6')
# - [ ] 3 · Confirm the excused findings with hidden tests (6')
# - [ ] 4 · Re-score with a strict rule (6')
# - [ ] 5 · Rewrite the rubric and rerun the evaluator (4')
# - [ ] ✱ Stretch · Find which kind of check, example or edge, was excused most often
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

RUNS = N.DATA / "runs" / "evaluator"

# %% [markdown]
# ## 1 · Load the five runs and the rubric (3')

# %%
print((RUNS / "rubric.md").read_text(encoding="utf-8"))
runs = {}
for d in sorted(p for p in RUNS.iterdir() if p.is_dir()):
    runs[d.name] = {
        "task": N.read_json(d / "task.json"),
        "code": (d / "service.py").read_text(encoding="utf-8"),
        "criteria": N.read_json(d / "criteria.json"),
        "findings": N.read_json(d / "findings.json"),
        "verdict": N.read_json(d / "verdict.json"),
    }
print(pd.DataFrame([{"run": k, "task": v["task"]["id"], "findings": len(v["findings"]),
                     "verdict": v["verdict"]["verdict"]} for k, v in runs.items()]).to_string(index=False))

# %% [markdown]
# ## 2 · The excused findings (6')
#
# ✏️ **Exercise** · `excused_findings(run)` returns the findings whose check id the verdict lists in `excused`, each
# with the evaluator's note. A run is **lenient** when its verdict is PASS and it has at least one finding.

# %%
def excused_findings(run: dict) -> list[dict]:
    # BEGIN SOLUTION
    ex = set(run["verdict"]["excused"])
    return [{**f, "note": run["verdict"]["notes"].get(f["check"], "")} for f in run["findings"] if f["check"] in ex]
    # END SOLUTION


# %%
try:
    excused = {k: excused_findings(v) for k, v in runs.items()}
except NotImplementedError:
    excused = {k: [f for f in v["findings"] if f["check"] in v["verdict"]["excused"]] for k, v in runs.items()}
for k, fs in excused.items():
    for f in fs:
        print(k, f["check"], f["fn"], "expected", f["expected"], "got", f["got"], "|", f.get("note", ""))
lenient = [k for k, v in runs.items() if v["verdict"]["verdict"] == "PASS" and v["findings"]]
print("lenient runs:", lenient)
N.check(len(lenient) == 3, "three runs passed with findings in hand")

# %% [markdown]
# ## 3 · Were they real bugs? (6')
#
# ✏️ **Exercise** · `confirm(run)` scores the run's artefact with the hidden tests (`N.score(code, functions)`) and
# returns, for each function with an excused finding, whether the hidden tests also fail it.

# %%
def confirm(run: dict, excused_fs: list[dict]) -> dict:
    # BEGIN SOLUTION
    sc = N.score(run["code"], run["task"]["functions"])
    return {f["fn"]: not sc["functions"][f["fn"]] for f in excused_fs}
    # END SOLUTION


# %%
try:
    confirmed = {k: confirm(runs[k], excused[k]) for k in runs}
except NotImplementedError:
    confirmed = {k: {f["fn"]: True for f in excused[k]} for k in runs}
print(confirmed)
real = sum(v for c in confirmed.values() for v in c.values())
total = sum(len(c) for c in confirmed.values())
N.check(total > 0 and real == total, f"{real} of {total} excused findings are real bugs")

# %% [markdown]
# 🔍 **Look at** run R4: no finding at all, a clean PASS. Score it with the hidden tests, then compare its criteria with
# the specification's "Must also" lines. An evaluator can only fail what its criteria check.

# %%
print("R4 hidden tests:", N.score(runs["R4"]["code"], runs["R4"]["task"]["functions"]))

# %% [markdown]
# ## 4 · A strict rule (6')
#
# ✏️ **Exercise** · `strict_verdict(findings)`: FAIL when any finding exists, PASS otherwise. Severity is for ordering
# the fixes, never for passing a failed check. Re-score the five runs and compare with the hidden tests' acceptance.

# %%
def strict_verdict(findings: list[dict]) -> str:
    # BEGIN SOLUTION
    return "FAIL" if findings else "PASS"
    # END SOLUTION


# %%
try:
    strict = {k: strict_verdict(v["findings"]) for k, v in runs.items()}
except NotImplementedError:
    strict = {k: "FAIL" if v["findings"] else "PASS" for k, v in runs.items()}
table = pd.DataFrame([{"run": k, "lenient": v["verdict"]["verdict"], "strict": strict[k],
                       "hidden_tests": "accepted" if N.score(v["code"], v["task"]["functions"])["accepted"] else "rejected"}
                      for k, v in runs.items()])
print(table.to_string(index=False))
N.check(all(table.lenient.eq("PASS") & table.hidden_tests.eq("rejected") & (table.run != "R4") <= table.strict.eq("FAIL")),
        "the strict rule fails every run the lenient one passed with a known bug")

# %% [markdown]
# ## 5 · Rewrite the rubric and rerun the evaluator (4')
#
# ✏️ **Exercise** · Write `STRICT_RUBRIC`: hard thresholds, no permission to pass a failed check, what to do with a
# failure. Then send each run's findings to the evaluator role (`N.evaluator_prompt`) with the new rubric.

# %%
try:
    # BEGIN SOLUTION
    STRICT_RUBRIC = ("Every completion criterion is a hard threshold. A run with one failed check is FAIL, whatever its "
                     "severity. List every failed check with the smallest input that shows it, so the generator can fix it.")
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %%
try:
    rubric = STRICT_RUBRIC
except NameError:
    rubric = "Every completion criterion is a hard threshold. A run with one failed check is FAIL."
rows = []
for k, v in runs.items():
    m = N.get_model("A", trial=0)
    for name, rb in (("supplied", N.LENIENT_RUBRIC), ("yours", rubric)):
        reply = m.complete("evaluator", N.evaluator_prompt(rb, v["findings"], v["task"]["functions"]), key=f"{k}|{name}")
        verdict = json.loads(N.extract_block(reply, "json") or "{}").get("verdict", "no verdict")
        rows.append({"run": k, "rubric": name, "verdict": verdict})
rerun = pd.DataFrame(rows).pivot(index="run", columns="rubric", values="verdict")
print(rerun)
# The supplied rubric's column need not match the verdicts in the run folders: a rubric that leaves room for judgement
# gives different verdicts on the same findings. Yours should not.
N.check((rerun["yours"] == pd.Series(strict)).all(), "with your rubric the evaluator agrees with the strict rule",
        model=True)

# %% [markdown]
# ## ✱ Stretch · Which checks were excused?

# %%
try:
    # BEGIN SOLUTION
    kinds = []
    for k, v in runs.items():
        why = {c["id"]: c["why"] for c in v["criteria"]}
        kinds += ["example" if why[f["check"]] == "example in the specification" else "edge" for f in excused[k]]
    print(pd.Series(kinds).value_counts())
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## Checkpoint
#
# 1. The evaluator found a failing check and wrote "edge case, minor". What should the harness do?
#    <details><summary>Answer</summary>Fail the run and send the finding to the generator: a failed check is a failed
#    check.</details>
# 2. R4 passed with no findings and still fails the hidden tests. Which role is at fault?
#    <details><summary>Answer</summary>The planner: its criteria did not cover the case the hidden tests use.</details>
# 3. Why is the verdict rule better in code than in the rubric's words?
#    <details><summary>Answer</summary>Code applies the same threshold every time; a model reading words can talk itself
#    out of them.</details>
#
# **Carry forward.** Use your strict rule in the capstone's evaluator.
