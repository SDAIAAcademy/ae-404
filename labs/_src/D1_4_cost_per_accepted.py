# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 1.4 · Price an accepted task
#
# Day 1 · Session 4 (What an accepted task costs) · 25 min.
#
# The head of the Digitisation Unit asks one question: the role-separated harness spends more per
# run, so is it worth it? You answer from 72 supplied run logs: the single-agent loop and the role-separated harness
# (criteria, evaluator, reset) on the twelve-task suite, three trials each, with stand-in A held fixed.
#
# **Reference state.** `data/logs/day1_runs.jsonl` (synthetic: written by the course's harness with the scripted
# stand-in). Nothing from another lab.
#
# **Tasks**
# - [ ] 1 · Load the 72 supplied runs (3')
# - [ ] 2 · Acceptance per design (5')
# - [ ] 3 · Cost and time per attempt and per accepted task (8')
# - [ ] 4 · Split the comparison by task length (6')
# - [ ] 5 · Write the call (3')
# - [ ] ✱ Stretch · Put a price on a million tokens at a paid model's rate and redo the comparison
#
# AI policy: an assistant may explain a trace or a library call; it does not write the analysis for you.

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

import pandas as pd
import nassakh as N

# %% [markdown]
# ## 1 · Load the runs (3')
#
# One row per run: the task, the design (`variant`), the trial, whether the hidden tests accepted it, and what it
# spent: model calls, tokens (in and out) and seconds on the stand-in's clock.

# %%
logs = pd.read_json(N.DATA / "logs" / "day1_runs.jsonl", lines=True)
logs["minutes"] = logs.seconds / 60
print(logs.shape)
print(logs.head(3).to_string())
N.check(len(logs) == 72, "72 runs: 2 designs x 12 tasks x 3 trials")

# %% [markdown]
# ## 2 · Acceptance per design (5')
#
# ✏️ **Exercise** · `acceptance(df)`: per variant, the number of runs, the number accepted and the acceptance rate.

# %%
def acceptance(df: pd.DataFrame) -> pd.DataFrame:
    # BEGIN SOLUTION
    return df.groupby("variant").agg(runs=("accepted", "size"), accepted=("accepted", "sum"),
                                     rate=("accepted", "mean"))
    # END SOLUTION


# %%
try:
    acc = acceptance(logs)
except NotImplementedError:
    acc = logs.groupby("variant").agg(runs=("accepted", "size"), accepted=("accepted", "sum"), rate=("accepted", "mean"))
print(acc)
N.check(acc.loc["role-separated", "rate"] > acc.loc["single", "rate"], "role separation is accepted more often")

# %% [markdown]
# ## 3 · Per attempt and per accepted task (8')
#
# ✏️ **Exercise** · `costs(df)`: per variant, mean tokens, calls and minutes **per run**, and total tokens, calls and
# minutes divided by the number of **accepted** runs. A failed run is not free: its cost is part of what the accepted
# ones cost.

# %%
def costs(df: pd.DataFrame) -> pd.DataFrame:
    # BEGIN SOLUTION
    g = df.groupby("variant")
    out = pd.DataFrame({"tokens_per_run": g.tokens.mean(), "calls_per_run": g.calls.mean(),
                        "minutes_per_run": g.minutes.mean()})
    acc_n = g.accepted.sum()
    out["tokens_per_accepted"] = g.tokens.sum() / acc_n
    out["calls_per_accepted"] = g.calls.sum() / acc_n
    out["minutes_per_accepted"] = g.minutes.sum() / acc_n
    return out.round(1)
    # END SOLUTION


# %%
try:
    cst = costs(logs)
except NotImplementedError:
    g = logs.groupby("variant")
    cst = pd.DataFrame({"tokens_per_run": g.tokens.mean(), "tokens_per_accepted": g.tokens.sum() / g.accepted.sum(),
                        "minutes_per_run": g.minutes.mean(), "minutes_per_accepted": g.minutes.sum() / g.accepted.sum()}).round(1)
print(cst.T)
N.check(cst.loc["single", "tokens_per_run"] < cst.loc["role-separated", "tokens_per_run"],
        "the single loop is cheaper per run")
N.check(cst.loc["single", "tokens_per_accepted"] > cst.loc["role-separated", "tokens_per_accepted"],
        "the single loop is dearer per accepted task")

# %% [markdown]
# 🔍 **Look at** both rows. Which design would a dashboard of "tokens per run" choose, and which would the unit head choose
# if she pays for working services?

# %% [markdown]
# ## 4 · By task length (6')
#
# ✏️ **Exercise** · Repeat acceptance and tokens per accepted task separately for the four-function tasks and the
# eight-function tasks (`functions` column). Where does role separation pay most?

# %%
try:
    # BEGIN SOLUTION
    by_len = logs.groupby(["functions", "variant"]).agg(runs=("accepted", "size"), rate=("accepted", "mean"),
                                                        tokens=("tokens", "sum"), accepted=("accepted", "sum"))
    by_len["tokens_per_accepted"] = (by_len.tokens / by_len.accepted.where(by_len.accepted > 0)).round(0)
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %%
try:
    print(by_len[["runs", "rate", "accepted", "tokens_per_accepted"]])
except NameError:
    print("finish step 4 first")

# %% [markdown]
# ## 5 · The call (3')
#
# ✏️ Write two sentences for the unit head: which design, by what measure, on which tasks; and what you would want measured
# before trusting it (number of trials, a second model, a real one).

# %%
try:
    # BEGIN SOLUTION
    call = (f"Role separation costs {cst.loc['role-separated', 'tokens_per_run'] / cst.loc['single', 'tokens_per_run']:.1f}x "
            f"the tokens per run but {cst.loc['single', 'tokens_per_accepted'] / cst.loc['role-separated', 'tokens_per_accepted']:.1f}x "
            "fewer tokens per accepted task, and the long tasks are where the single loop almost never finishes. "
            "Three trials on one stand-in model are a pilot: Day 4 adds intervals and a second model.")
    print(call)
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## ✱ Stretch · A price
#
# Free models cost calls against a daily limit, not money. Choose a paid model's blended price per million tokens from
# its provider's page and redo step 3 in riyals.

# %%
try:
    # BEGIN SOLUTION
    PRICE = 5.0  # riyals per million tokens, blended: a number to replace with a provider's, not a quote
    print((cst[["tokens_per_run", "tokens_per_accepted"]] * PRICE / 1e6).round(4).rename(columns=lambda c: c.replace("tokens", "SAR")))
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## Checkpoint
#
# 1. Design X costs 3,000 tokens per run and is accepted 10% of the time; design Y costs 4,500 and is accepted 60%.
#    Which is cheaper per accepted task?
#    <details><summary>Answer</summary>Y: 7,500 tokens per accepted task against X's 30,000.</details>
# 2. Why count the failed runs' tokens in the cost of the accepted ones?
#    <details><summary>Answer</summary>They were spent to get the accepted ones; leaving them out makes a design that
#    fails often look cheap.</details>
# 3. On which tasks did role separation pay most here, and why?
#    <details><summary>Answer</summary>The eight-function tasks: the single loop wraps up early and leaves bugs that no
#    one checks.</details>
#
# **Carry forward.** "Tokens and minutes per accepted task" is the cost line the capstone README reports.
