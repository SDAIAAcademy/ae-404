# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 4.2 · Trials, intervals and calls
#
# Day 4 · Session 2 (Repeated trials and intervals) · 25 min.
#
# The unit ran the whole ablation matrix on stand-in A: five variants, the twelve tasks of the suite, five trials each.
# You report success in every trial and in any trial, put an interval on what each component is worth, compute what an
# accepted task costs per variant, and make a keep, simplify or remove call per component.
#
# **Reference state.** `data/ablation/ablation_A.csv` (300 runs). `nassakh.pass_hat_k`, `pass_at_k` and
# `bootstrap_diff` are the reference implementations to compare yours with. Nothing from Lab 4.1.
#
# **Tasks**
# - [ ] 1 · Load the supplied results (2')
# - [ ] 2 · Success in every trial and in any trial (6')
# - [ ] 3 · Bootstrap intervals over tasks (8')
# - [ ] 4 · Cost and time per accepted task (4')
# - [ ] 5 · Keep, simplify or remove (5')
# - [ ] ✱ Stretch · Bootstrap over runs instead of tasks and explain why the intervals differ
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

import math
import random
import pandas as pd
import nassakh as N

# %% [markdown]
# ## 1 · Load (2')

# %%
df = pd.read_csv(N.DATA / "ablation" / "ablation_A.csv")
df["minutes"] = df.seconds / 60
print(df.shape, df.variant.unique().tolist())
print(df.groupby("variant").accepted.mean().round(3))
N.check(len(df) == 5 * 12 * 5, "300 runs: 5 variants x 12 tasks x 5 trials")

# %% [markdown]
# ## 2 · Every trial and any trial (6')
#
# With n trials of a task of which c were accepted, the chance that k fresh trials are **all** accepted is estimated by
# C(c, k) / C(n, k) (pass^k); the chance that **at least one** is accepted by 1 − C(n − c, k) / C(n, k) (pass@k).
# Average over tasks.
#
# ✏️ **Exercise** · `every_and_any(df, k)`: one row per variant with pass^k and pass@k.

# %%
def every_and_any(df: pd.DataFrame, k: int) -> pd.DataFrame:
    # BEGIN SOLUTION
    rows = []
    for v, g in df.groupby("variant"):
        per_task = g.groupby("task").accepted.agg(["sum", "size"])
        every = (per_task.apply(lambda r: math.comb(r["sum"], k) / math.comb(r["size"], k), axis=1)).mean()
        anyk = (per_task.apply(lambda r: 1 - math.comb(r["size"] - r["sum"], k) / math.comb(r["size"], k), axis=1)).mean()
        rows.append({"variant": v, f"pass^{k}": round(every, 3), f"pass@{k}": round(anyk, 3)})
    return pd.DataFrame(rows).set_index("variant")
    # END SOLUTION


# %%
by_task = {v: g.groupby("task").accepted.apply(list).to_dict() for v, g in df.groupby("variant")}
ref = pd.DataFrame({k: {v: round(N.pass_hat_k(t, k), 3) for v, t in by_task.items()} for k in (1, 3, 5)})
ref.columns = ["pass^1", "pass^3", "pass^5"]
try:
    mine = every_and_any(df, 3)
    N.check((mine["pass^3"] - ref["pass^3"]).abs().max() < 1e-3, "your pass^3 matches the reference")
except NotImplementedError:
    print("✏️ exercise not done yet: the reference values follow")
ref["pass@3"] = [round(N.pass_at_k(by_task[v], 3), 3) for v in ref.index]
print(ref)

# %% [markdown]
# 🔍 **Look at** the full harness: accepted in 62% of runs, but the chance that three trials in a row all pass is far
# lower. Which number would the unit head need before Nassakh runs unattended overnight?

# %% [markdown]
# ## 3 · Intervals over tasks (8')
#
# The difference that matters is acceptance with the component minus acceptance without it. Trials of one task are not
# independent (an easy task passes often), so resample **whole tasks**: draw twelve tasks with replacement, average
# their per-task differences, repeat 2,000 times, and take the 2.5th and 97.5th percentiles.
#
# ✏️ **Exercise** · `boot_diff(df, a, b, n=2000, seed=0)` returns (difference b − a, low, high).

# %%
def boot_diff(df: pd.DataFrame, a: str, b: str, n: int = 2000, seed: int = 0) -> tuple:
    # BEGIN SOLUTION
    rng = random.Random(seed)
    per = df.groupby(["task", "variant"]).accepted.mean().unstack()
    d = (per[b] - per[a]).tolist()
    boots = sorted(sum(rng.choice(d) for _ in d) / len(d) for _ in range(n))
    return round(sum(d) / len(d), 3), round(boots[int(0.025 * n)], 3), round(boots[int(0.975 * n) - 1], 3)
    # END SOLUTION


# %%
effects = []
for c in N.COMPONENTS:
    try:
        est, lo, hi = boot_diff(df, "full", "no-" + c)
    except NotImplementedError:
        est, lo, hi = N.bootstrap_diff(df, "full", "no-" + c)
    effects.append({"component": c, "removing it changes acceptance by": est, "low": lo, "high": hi})
effects = pd.DataFrame(effects).set_index("component")
print(effects)
N.check((effects.high < 0).all(), "on stand-in A, removing any one component lowers acceptance")

# %% [markdown]
# ## 4 · Cost and time per accepted task (4')
#
# ✏️ **Exercise** · Per variant: tokens and minutes per run, and per accepted run.

# %%
try:
    # BEGIN SOLUTION
    g = df.groupby("variant")
    cost = pd.DataFrame({"tokens_per_run": g.tokens.mean(), "tokens_per_accepted": g.tokens.sum() / g.accepted.sum(),
                         "minutes_per_run": g.minutes.mean(), "minutes_per_accepted": g.minutes.sum() / g.accepted.sum()})
    print(cost.round(1))
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## 5 · Keep, simplify or remove (5')
#
# ✏️ **Exercise** · A rule, written down before you look: **keep** a component when removing it lowers acceptance and
# the whole interval is below zero; **remove** it when the interval includes zero and the component costs tokens;
# **simplify** when it includes zero but the component carries a duty no metric here measures (a person's approval,
# say). Apply it and write one line per component.

# %%
try:
    # BEGIN SOLUTION
    for c, r in effects.iterrows():
        verdict = "keep" if r.high < 0 else "remove or simplify"
        print(f"{c:10s} {verdict}: removing it changes acceptance by {r.iloc[0]:+.2f} ({r.low:+.2f} to {r.high:+.2f})")
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## ✱ Stretch · Resample runs instead of tasks
#
# Treat the 60 runs per variant as independent: resample the runs of each variant separately and take the difference.
# Compare with the intervals of step 3. Why do they differ, and which one belongs in a report?

# %%
try:
    # BEGIN SOLUTION
    rng = random.Random(1)
    for c in ("reset", "memory"):
        a = df[df.variant == "full"].accepted.tolist()
        b = df[df.variant == "no-" + c].accepted.tolist()
        boots = sorted(sum(rng.choice(b) for _ in b) / len(b) - sum(rng.choice(a) for _ in a) / len(a) for _ in range(2000))
        print(f"{c}: over runs {boots[50]:+.3f} to {boots[1949]:+.3f} | over tasks {effects.loc[c, 'low']:+.3f} to "
              f"{effects.loc[c, 'high']:+.3f}")
    print("Resampling tasks keeps each task's two variants together, so a hard task counts against both and its "
          "difficulty cancels out of the difference; resampling runs separately loses that pairing. It also treats "
          "the five trials of a task as independent, which they are not. Report the interval over tasks: the question "
          "is about tasks like these.")
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## Checkpoint
#
# 1. A variant has pass@5 of 1.0 and pass^5 of 0.0. What does that say?
#    <details><summary>Answer</summary>Every task can be done, and no task is done reliably: retries hide the
#    unreliability.</details>
# 2. Why resample tasks, not runs?
#    <details><summary>Answer</summary>Runs of one task are correlated, the two variants are paired by task, and the
#    question is about tasks like these.</details>
# 3. An interval from −0.12 to +0.04. Keep the component?
#    <details><summary>Answer</summary>Not on this evidence alone: the data allow no effect. Remove it if it costs, or
#    run more tasks.</details>
#
# **Carry forward.** The capstone README reports pass^k, an interval per component and cost per accepted task.
