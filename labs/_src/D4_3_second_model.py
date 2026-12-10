# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 4.3 · Rerun on a second model
#
# Day 4 · Session 3 (Retesting after a model change) · 25 min.
#
# Every component encodes an assumption about the model. The reset assumes a model that wraps up early as its window
# fills; the memory notes assume a model that repeats the mistakes of earlier runs. Model B, the second model, has a far
# larger window and makes fewer of those mistakes. You rerun two variants, the harness without the reset and the
# harness without the memory notes, beside the full harness on both models, put an interval on each difference per
# model, find the component that no longer pays, and write the note that goes in Nassakh's changelog.
#
# **Reference state.** The twelve suite tasks and the two stand-in profiles in `nassakh.py`;
# `data/reference/d4_3_retest.json` holds the course's run of this lab for comparison. Nothing from Lab 4.2.
#
# **Model.** Without a key, model A is `stand-in-A` and model B is `stand-in-B`. With `HE_PROVIDER=openrouter` they
# are `HE_MODEL` and `HE_MODEL_B` (see labs/README.md), and the lab cuts itself to two tasks and two trials: about
# 200 calls. A check marked ℹ️ is about what the models did: with hosted models it reports and does not stop.
#
# **Tasks**
# - [ ] 1 · Run the full harness and two variants on model A (6')
# - [ ] 2 · Run them on model B, the second model (6')
# - [ ] 3 · A difference with an interval per model (6')
# - [ ] 4 · Find the component that no longer pays (4')
# - [ ] 5 · Write the retest note (3')
# - [ ] ✱ Stretch · Check whether the evaluator still pays on the second model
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

import pandas as pd
import nassakh as N

C = N.COMPONENTS
VARIANTS = {"full": C, "no-reset": tuple(x for x in C if x != "reset"), "no-memory": tuple(x for x in C if x != "memory")}
SUITE = [N.task(f"T{i:02d}") for i in range(1, 13)]
SEED, TRIALS = 2407, 5
if N.hosted():  # a hosted model: one four-function and one eight-function task, two trials
    SUITE, TRIALS = [N.task("T01"), N.task("T09")], 2
NAMES = {"A": N.get_model("A").name, "B": N.get_model("B").name}
print(NAMES)
print({p: {k: N.PROFILES[p][k] for k in ("context_window", "wrap_fill")} for p in "AB"}, "(the profiles of the stand-ins)")

# %% [markdown]
# ## 1 and 2 · The runs (12')
#
# Five trials of each of the three harnesses on the twelve tasks, on each model: 3 × 12 × 5 × 2 = 360 runs, a few
# seconds with the stand-ins. The whole matrix on hosted models would take thousands of calls and hours: that is a
# job for a night and a budget planned as in Lab 4.1, which is why the hosted run here is a small slice.

# %%
runs = []
for prof in ("A", "B"):
    for r in N.run_matrix(VARIANTS, SUITE, TRIALS, profile=prof, seed=SEED):
        runs.append({**r, "model": "model " + prof})
runs = pd.DataFrame(runs)
runs["minutes"] = runs.seconds / 60
print(runs.groupby(["model", "variant"]).agg(accepted=("accepted", "mean"), tokens=("tokens", "mean"),
                                            minutes=("minutes", "mean")).round(3))
print(len(runs), "runs,", int(runs.calls.sum()), "model calls")
ref = pd.DataFrame(N.reference("d4_3_retest"))
N.check(int(runs.accepted.sum()) == int(ref.accepted.sum()), "the same runs as the course's reference", model=True)

# %% [markdown]
# ## 3 · The difference per model (6')
#
# ✏️ **Exercise** · `per_model(runs, component)`: for each model, the change in acceptance when the component is
# removed, with a 95% interval over tasks (`N.bootstrap_diff`, or your `boot_diff` from Lab 4.2), and the tokens and
# minutes per accepted task with and without it.

# %%
def per_model(runs: pd.DataFrame, component: str) -> pd.DataFrame:
    # BEGIN SOLUTION
    out = []
    for m, g in runs.groupby("model"):
        est, lo, hi = N.bootstrap_diff(g, "full", "no-" + component)
        row = {"model": m, "change": est, "low": lo, "high": hi}
        for v, label in (("full", "with"), ("no-" + component, "without")):
            s = g[g.variant == v]
            n = max(int(s.accepted.sum()), 1)  # no accepted run: the cost of the runs, as a floor
            row[f"tokens/acc {label}"] = int(round(s.tokens.sum() / n))
            row[f"min/acc {label}"] = round(s.minutes.sum() / n, 1)
        out.append(row)
    return pd.DataFrame(out).set_index("model")
    # END SOLUTION


# %%
effects = {}
for comp in ("reset", "memory"):
    try:
        effects[comp] = per_model(runs, comp)
    except NotImplementedError:
        effects[comp] = pd.DataFrame(N.reference("d4_3_effects")[comp]).set_index("model")
    print(f"removing the {comp}\n", effects[comp].T, "\n")
N.check(effects["reset"].loc["model A", "high"] < 0 and effects["memory"].loc["model A", "high"] < 0,
        "on A, removing the reset or the memory notes lowers acceptance", model=True)
N.check(all(effects[c].loc["model B", "low"] <= 0 <= effects[c].loc["model B", "high"] for c in effects),
        "on B, both intervals include zero", model=True)

# %% [markdown]
# ## 4 · The component that no longer pays (4')
#
# ✏️ **Exercise** · `call(row)` applies the rule of Lab 4.2 to one model's row: **keep** when the whole interval is
# below zero; otherwise **remove** when an accepted task costs more tokens with the component than without it, and
# **simplify** when the component no longer buys acceptance but still saves tokens. Apply it to both components on
# both models. Which component no longer pays on model B, and what is left of the other one?

# %%
def call(row) -> str:
    # BEGIN SOLUTION
    if row["high"] < 0:
        return "keep"
    return "remove" if row["tokens/acc with"] > row["tokens/acc without"] else "simplify"
    # END SOLUTION


# %%
try:
    calls = pd.DataFrame({comp: e.apply(call, axis=1) for comp, e in effects.items()})
except NotImplementedError:
    calls = pd.DataFrame(N.reference("d4_3_effects")["calls"])
print(calls)
b = {comp: e.loc["model B"] for comp, e in effects.items()}
print(f"On B, removing the memory notes changes acceptance by {b['memory']['change']:+.2f} "
      f"({b['memory']['low']:+.2f} to {b['memory']['high']:+.2f}), and an accepted task costs "
      f"{int(b['memory']['tokens/acc with']):,} tokens with them against {int(b['memory']['tokens/acc without']):,} without.")
print(f"On B, removing the reset changes acceptance by {b['reset']['change']:+.2f} "
      f"({b['reset']['low']:+.2f} to {b['reset']['high']:+.2f}); an accepted task costs "
      f"{int(b['reset']['tokens/acc with']):,} tokens with it against {int(b['reset']['tokens/acc without']):,} without.")
N.check(calls.loc["model B", "memory"] == "remove" and calls.loc["model B", "reset"] == "simplify",
        "on B the memory notes no longer pay; the reset no longer buys acceptance and still saves tokens", model=True)

# %% [markdown]
# 🔍 **Look at** the reset on model B. It never rescued a run, because B did not wrap up early; it still keeps each
# prompt short. Which cheaper mechanism would keep that saving without a fresh agent and a hand-off file?

# %% [markdown]
# ## 5 · The retest note (3')
#
# ✏️ Write four or five lines for the changelog: the models, what was run, each result with its interval, and the
# decision per component (keep, simplify or remove) with what would make you revisit it.

# %%
try:
    # BEGIN SOLUTION
    r, m = effects["reset"], effects["memory"]
    fmt = lambda e, k: f"{e.loc[k, 'change']:+.2f} ({e.loc[k, 'low']:+.2f} to {e.loc[k, 'high']:+.2f})"
    note = f"""Retest 2026-11, reset and memory components. Models: A {NAMES['A']}, B {NAMES['B']}.
Ran full, no-reset and no-memory, {len(SUITE)} suite tasks x {TRIALS} trials per model, seed {SEED}.
Removing the reset: A {fmt(r, 'model A')}; B {fmt(r, 'model B')}.
Removing the memory notes: A {fmt(m, 'model A')}; B {fmt(m, 'model B')}.
Decision on B: remove the memory notes (no measured gain, more tokens per accepted task); simplify the reset to a
plain context trim (no fresh agent, no hand-off file). Keep both on A. Revisit when the suite gains tasks that
repeat the lessons in the notes, or if B's acceptance on the eight-function tasks falls."""
    print(note)
    # END SOLUTION
except (NotImplementedError, KeyError):
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## ✱ Stretch · The evaluator on the second model
#
# Run one more variant on model B, the harness without the evaluator, and repeat step 3 for it. Does a stronger model
# still need a separate evaluator on these tasks?

# %%
try:
    # BEGIN SOLUTION
    extra = pd.DataFrame(N.run_matrix({"no-evaluator": tuple(x for x in C if x != "evaluator")}, SUITE, TRIALS,
                                      profile="B", seed=SEED))
    extra["model"], extra["minutes"] = "model B", extra.seconds / 60
    both = pd.concat([runs[runs.model == "model B"], extra])
    print(per_model(both, "evaluator").T)
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## Checkpoint
#
# 1. Why does a component stop paying when the model changes?
#    <details><summary>Answer</summary>It was built for a weakness of the old model; the new model no longer has it.</details>
# 2. On model B the reset's interval is from 0.00 to 0.00, and an accepted task costs fewer tokens with it. Remove it?
#    <details><summary>Answer</summary>No: it no longer buys success, but it still saves tokens. Simplify it to the part
#    that saves them, and record the decision with the date and the models.</details>
# 3. What should trigger a retest?
#    <details><summary>Answer</summary>Any change of model, and any change to a component's assumption, before the
#    change reaches production.</details>
#
# **Carry forward.** The capstone's follow-up task repeats the ablation on a second model.
