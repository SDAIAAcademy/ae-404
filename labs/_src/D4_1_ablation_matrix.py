# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 4.1 · An ablation matrix within budget
#
# Day 4 · Session 1 (Ablation with the model held fixed) · 25 min.
#
# The unit head will decide which of Nassakh's four components to keep. The question for each is the same:
# with the model held fixed, what happens to acceptance, cost and time when this one component is removed? The unit
# has **1,500 model calls** for the study. You read a pilot's costs, count what candidate matrices of variants, tasks
# and trials would need, choose one that fits and answers the question, and run a slice of it to check the pilot.
#
# **Reference state.** `data/ablation/pilot.json`: one trial of each of the five variants (full, and full without one
# component) on three tasks of the 12-task suite, run on stand-in A. Nothing from Day 3.
#
# **Tasks**
# - [ ] 1 · Read the pilot costs (3')
# - [ ] 2 · Count the calls of a matrix (5')
# - [ ] 3 · Find the matrices that fit the budget (6')
# - [ ] 4 · Choose one and justify it (4')
# - [ ] 5 · Run a slice and compare with the pilot (7')
# - [ ] ✱ Stretch · Add a margin for retries and rate limits and choose again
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

import itertools
import pandas as pd
import nassakh as N

PILOT = N.read_json(N.DATA / "ablation" / "pilot.json")
BUDGET = PILOT["budget_calls"]
VARIANTS = {"full": N.COMPONENTS, **{"no-" + c: tuple(x for x in N.COMPONENTS if x != c) for c in N.COMPONENTS}}
print("budget:", BUDGET, "calls | suite:", len(PILOT["suite"]), "tasks | variants:", list(VARIANTS))

# %% [markdown]
# ## 1 · The pilot (3')
#
# One run per variant on T01 (four functions), T05 (four) and T10 (eight). A run's calls depend on the components:
# the evaluator and its fix rounds add calls, a missing criteria file ends runs early.

# %%
pilot = pd.DataFrame(PILOT["runs"])
per_run = pilot.groupby("variant").calls.mean()
print(pilot.pivot(index="variant", columns="task", values="calls"))
print("mean calls per run:", per_run.round(1).to_dict())

# %% [markdown]
# ## 2 · Count the calls (5')
#
# ✏️ **Exercise** · `calls_needed(variants, tasks, trials)`: the calls a matrix needs, using each variant's mean calls
# per run from the pilot. Every variant runs every task, every trial.

# %%
def calls_needed(variants: list[str], tasks: int, trials: int) -> int:
    # BEGIN SOLUTION
    return round(sum(per_run[v] for v in variants) * tasks * trials)
    # END SOLUTION


# %%
try:
    whole = calls_needed(list(VARIANTS), 12, 5)
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use the supplied count")

    def calls_needed(variants: list[str], tasks: int, trials: int) -> int:  # the supplied version
        return round(sum(per_run[v] for v in variants) * tasks * trials)

    whole = calls_needed(list(VARIANTS), 12, 5)
print("five variants x 12 tasks x 5 trials:", whole, "calls")
N.check(whole > BUDGET, "the whole matrix does not fit the budget")

# %% [markdown]
# ## 3 · Matrices that fit (6')
#
# ✏️ **Exercise** · List the candidates: the five variants, or full with two of the components; 6, 8, 10 or 12 tasks;
# 3, 4 or 5 trials. Keep those that fit the budget, with the calls they need and how many runs each variant gets.

# %%
try:
    # BEGIN SOLUTION
    sets = {"all five": list(VARIANTS), "full, no-evaluator, no-reset": ["full", "no-evaluator", "no-reset"]}
    cand = pd.DataFrame([{"variants": name, "tasks": t, "trials": k, "calls": calls_needed(vs, t, k),
                          "runs_per_variant": t * k}
                         for (name, vs), t, k in itertools.product(sets.items(), (6, 8, 10, 12), (3, 4, 5))])
    fits = cand[cand.calls <= BUDGET].sort_values(["variants", "calls"], ascending=[True, False])
    # END SOLUTION
except NotImplementedError:
    fits = None
    print("✏️ exercise not done yet: the next cells use what exists")
print(fits.to_string(index=False) if fits is not None else "")

# %% [markdown]
# ## 4 · Choose (4')
#
# ✏️ Choose one matrix and justify it in two sentences. Three rules to weigh: every component the question names
# must have its variant; tasks differ more than trials do, so tasks buy more certainty than trials; and success in
# every one of k trials needs k of at least 3 to say anything about reliability.

# %%
try:
    # BEGIN SOLUTION
    choice = {"variants": list(VARIANTS), "tasks": 12, "trials": 3}
    print(choice, calls_needed(choice["variants"], 12, 3), "calls")
    print("All five variants, because the question is about every component; all twelve tasks, because the "
          "difference between tasks is the larger source of variation; three trials, the least that says something "
          "about success in every trial. Five trials would need about 2,240 calls.")
    # END SOLUTION
except NotImplementedError:
    choice = {"variants": list(VARIANTS), "tasks": 12, "trials": 3}
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## 5 · Run a slice (7')
#
# Run two variants of your choice on four tasks, two trials each, and compare the calls per run with the pilot. A
# pilot of three runs per variant is itself a small sample. With a hosted model this slice is about 130 calls: count
# it against the call budget your trainer set before you run it.

# %%
SLICE = ["full", "no-evaluator"]
rows = N.run_matrix({v: VARIANTS[v] for v in SLICE}, [N.task(t) for t in ("T02", "T04", "T09", "T11")], 2,
                    profile="A", seed=2405)
sl = pd.DataFrame(rows)
cmp_ = pd.DataFrame({"pilot": per_run[SLICE], "slice": sl.groupby("variant").calls.mean()}).round(1)
cmp_["ratio"] = (cmp_.slice / cmp_.pilot).round(2)
print(cmp_)
print("the chosen matrix at the slice's rate:",
      round(calls_needed(choice["variants"], choice["tasks"], choice["trials"]) * cmp_.ratio.mean()), "calls")

# %% [markdown]
# 🔍 **Look at** the ratio. If the slice costs more per run than the pilot, does your choice still fit? What would you
# drop first: a trial, a task or a variant?

# %% [markdown]
# ## ✱ Stretch · A margin
#
# Free hosted models limit requests per minute and per day, and some calls fail and are retried. Keep 20% of the budget
# in reserve and choose again.

# %%
try:
    # BEGIN SOLUTION
    margin = int(BUDGET * 0.8)
    again = cand[(cand.calls <= margin) & (cand.variants == "all five")].sort_values(["tasks", "trials"], ascending=False)
    print("with a 20% margin (", margin, "calls):")
    print(again.head(3).to_string(index=False))
    # END SOLUTION
except (NotImplementedError, NameError):
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## Checkpoint
#
# 1. Why hold the model fixed in an ablation?
#    <details><summary>Answer</summary>So that a difference in acceptance comes from the component removed, not from the
#    model.</details>
# 2. With a fixed budget, why prefer more tasks to more trials?
#    <details><summary>Answer</summary>Tasks differ more than repeated trials of one task, and the interval is computed
#    over tasks.</details>
# 3. What does a pilot of one run per variant and task not tell you?
#    <details><summary>Answer</summary>How much calls vary: the slice is the check.</details>
#
# **Carry forward.** Lab 4.2 analyses the unit's own run of the whole matrix (five trials), made with a larger budget.
