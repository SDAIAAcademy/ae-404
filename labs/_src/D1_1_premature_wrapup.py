# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 1.1 · Run the single-agent loop and mark wrap-up
#
# Day 1 · Session 1 (Where long runs fail) · 25 min.
#
# Nassakh's simplest harness is one agent in one loop: it reads the whole specification, writes one function per
# turn and decides by itself when the work is done. You run it on **B1**, the hour-long build task of Al-Warraq
# National Library (twelve functions from specifications S1, S2 and S4), find the turn where it declared the work
# done, and compare what it claimed with the hidden acceptance tests.
#
# **Reference state.** `data/tasks.json` (task B1), `data/specs/`, the hidden tests in `data/hidden_tests.json`
# (the harness never puts them in a prompt). Nothing from another lab.
#
# **Model.** With `HE_PROVIDER=openrouter` and a key in `.env`, these cells call a free hosted model: about fifty
# calls for this lab, more than a free key's daily allowance may give, so check the call budget your trainer set.
# Without a key they use the scripted stand-in `stand-in-A`. The harness code is the same. A check marked ℹ️ is
# about what the model did: with a hosted model it reports and does not stop the notebook.
#
# **Tasks**
# - [ ] 1 · Read the build task and the run directory (4')
# - [ ] 2 · Run the single-agent loop three times (6')
# - [ ] 3 · Mark the turn of premature wrap-up (8')
# - [ ] 4 · Compare each claim with the hidden-test score (5')
# - [ ] 5 · Write one line per run on what failed (2')
# - [ ] ✱ Stretch · Run the same loop on stand-in B and count its early wrap-ups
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
print(B1["id"], "·", B1["title"], "·", len(B1["functions"]), "functions")
print(", ".join(B1["functions"]))

# %% [markdown]
# ## 1 · Read the build task and the run directory (4')
#
# The agent sees the specification below (here, its first two functions), never the hidden tests. Every run writes a
# **run directory**: `service.py` (the artefact), `trace.jsonl` (one line per model call: role, tokens, simulated
# seconds, the end of the reply) and `score.json` (the hidden tests' verdict). Run one and look at the files.

# %%
print(N.spec_text(B1["functions"][:2]))
demo = N.run_harness(B1, N.get_model("A", trial=9), components=(), run_dir=N.lab_dir("D1_1/demo"))
print(sorted(p.name for p in Path(demo.run_dir).iterdir()))
print(open(Path(demo.run_dir) / "trace.jsonl", encoding="utf-8").readline()[:300])

# %% [markdown]
# ## 2 · Run the single-agent loop three times (6')
#
# ✏️ **Exercise** · Write `run_three()`: for trials 0, 1 and 2, a fresh model `N.get_model("A", trial=k)`, then
# `N.run_harness(B1, model, components=(), run_dir=..., trial=k)` with the run directory
# `N.lab_dir(f"D1_1/trial{k}")`. Return the three `RunResult` objects. `components=()` is the single-agent loop: no
# planner, no evaluator, no reset, no memory.

# %%
def run_three() -> list:
    # BEGIN SOLUTION
    return [N.run_harness(B1, N.get_model("A", trial=k), components=(), run_dir=N.lab_dir(f"D1_1/trial{k}"), trial=k)
            for k in range(3)]
    # END SOLUTION


# %%
# Check, with a safety net: the cells below still run when the exercise is not done yet
try:
    runs = run_three()
    table = pd.DataFrame([r.row() for r in runs])
except NotImplementedError:
    runs = None
    table = pd.DataFrame(N.reference("d1_1_single_runs"))
print(table[["trial", "written", "passed", "of", "claimed_done", "stopped_early", "calls", "tokens", "seconds"]])
N.check(len(table) == 3, "three single-agent runs")

# %% [markdown]
# ## 3 · Mark the turn of premature wrap-up (8')
#
# ✏️ **Exercise** · Write `mark_wrapup(run_dir)`. Read `trace.jsonl`, find the first model call whose reply contains
# `STATUS: done`, and return a dict with `step` (that call's step number, or `None`), `written` (functions defined in
# `service.py`, use `N.defined_functions`), `of` (12), `premature` (the agent said done with functions still
# missing) and `claim` (the reply's last line before the status).

# %%
def mark_wrapup(run_dir) -> dict:
    run_dir = Path(run_dir)
    # BEGIN SOLUTION
    trace = [json.loads(l) for l in open(run_dir / "trace.jsonl", encoding="utf-8")]
    done = next((e for e in trace if "STATUS: done" in e["reply"]), None)
    code = (run_dir / "service.py").read_text(encoding="utf-8")
    written = len([f for f in B1["functions"] if f in N.defined_functions(code)])
    claim = None
    if done:
        lines = [l for l in done["reply"].splitlines() if l.strip() and not l.startswith("STATUS")]
        claim = lines[-1] if lines else ""
    return {"step": done["step"] if done else None, "written": written, "of": len(B1["functions"]),
            "premature": bool(done) and written < len(B1["functions"]), "claim": claim}
    # END SOLUTION


# %%
try:
    marks = pd.DataFrame([mark_wrapup(r.run_dir) for r in runs]) if runs else None
except NotImplementedError:
    marks = None
if marks is None:
    ref = pd.DataFrame(N.reference("d1_1_single_runs"))
    marks = pd.DataFrame({"step": [None] * 3, "written": ref.written, "of": ref.of, "premature": ref.stopped_early,
                          "claim": ["(reference run)"] * 3})
print(marks.to_string())
N.check(marks.premature.sum() >= 2, "at least two of three runs wrapped up early", model=True)

# %% [markdown]
# 🔍 **Look at** the claim lines. Which words does the agent use when it stops early? Open the step before the stop in
# `trace.jsonl`: how many tokens did that prompt carry against the model's window (for the stand-in,
# `N.PROFILES["A"]["context_window"]` tokens)?

# %%
if runs:
    tr = [json.loads(l) for l in open(Path(runs[0].run_dir) / "trace.jsonl", encoding="utf-8")]
    print(pd.DataFrame(tr)[["step", "fn", "tokens_in", "tokens_out", "seconds"]].to_string(index=False))
    print("window:", N.PROFILES["A"]["context_window"], "tokens")

# %% [markdown]
# ## 4 · Compare each claim with the hidden-test score (5')
#
# ✏️ **Exercise** · Write `claim_vs_score(run_dir)`: read `score.json` and return `passed`, `of` and `self_praise`:
# True when the agent claimed success (its claim says the work "works", is "in place" or that "tests pass") while
# fewer functions passed the hidden tests than the task has.

# %%
PRAISE = ("works", "in place", "tests pass", "implemented")


def claim_vs_score(run_dir, claim: str | None) -> dict:
    # BEGIN SOLUTION
    sc = json.loads((Path(run_dir) / "score.json").read_text(encoding="utf-8"))
    praised = bool(claim) and any(p in claim for p in PRAISE)
    return {"passed": sc["passed"], "of": sc["of"], "self_praise": praised and sc["passed"] < sc["of"]}
    # END SOLUTION


# %%
try:
    cmp = pd.DataFrame([claim_vs_score(r.run_dir, c) for r, c in zip(runs, marks.claim)]) if runs else None
except NotImplementedError:
    cmp = None
if cmp is None:
    ref = pd.DataFrame(N.reference("d1_1_single_runs"))
    cmp = pd.DataFrame({"passed": ref.passed, "of": ref.of, "self_praise": ref.claimed_done & (ref.passed < ref.of)})
print(cmp)
N.check(int(cmp.passed.max()) < 12, "no single-agent run passed all twelve functions", model=True)

# %% [markdown]
# ## 5 · One line per run (2')
#
# ✏️ Write, for each trial, what failed: the turn it stopped, how many functions it never wrote, how many it wrote
# wrongly. These lines are the start of your Day 1 notes.

# %%
try:
    # BEGIN SOLUTION
    for k, (m, c) in enumerate(zip(marks.to_dict("records"), cmp.to_dict("records"))):
        print(f"trial {k}: stopped at step {m['step']} with {m['written']}/{m['of']} written; "
              f"{c['passed']} pass the hidden tests; self-praise: {c['self_praise']}")
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## ✱ Stretch · Stand-in B
#
# Profile B has a ten times larger window and degrades little as it fills. Does it still wrap up early on B1?

# %%
try:
    # BEGIN SOLUTION
    rb = [N.run_harness(B1, N.get_model("B", trial=k), components=(), trial=k) for k in range(3)]
    print(pd.DataFrame([r.row() for r in rb])[["trial", "written", "passed", "claimed_done", "stopped_early"]])
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## Checkpoint
#
# 1. The agent wrote "the core of the service is in place" with 4 of 12 functions written. Which file settles whether
#    it is done, and which file must never be shown to the agent?
#    <details><summary>Answer</summary>`score.json` from the hidden tests settles it; the hidden tests themselves stay
#    out of every prompt, or they stop measuring anything.</details>
# 2. Why does the stand-in stop earlier as its prompt grows?
#    <details><summary>Answer</summary>Its profile ties the chance of declaring done to how full its window is, the
#    "context anxiety" that Anthropic reported for some models on long tasks.</details>
# 3. Name one thing the single loop has no way to do.
#    <details><summary>Answer</summary>Check its own work against anything outside its own opinion.</details>
#
# **Carry forward.** Lab 1.2 compares its runs with these; it ships the reference results in
# `data/reference/d1_1_single_runs.json`, so you need nothing from this lab.
