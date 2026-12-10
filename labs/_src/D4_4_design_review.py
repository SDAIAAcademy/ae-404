# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 4.4 · Review a design record
#
# Day 4 · Session 4 (Harness design review) · 25 min.
#
# The cataloguing lead proposes a five-agent design for the unit's subject-heading work and asks the unit head to adopt it. Her
# design record makes five claims. You check each claim against the measurements she attached, decide per component,
# and write a review that the unit head can act on, with a two-minute defence of it.
#
# **Reference state.** `data/design/record.md` (the record) and `data/design/comparison.csv` (ten batches, five
# trials, three designs on one model). Both are synthetic, prepared for this exercise. Nothing from Lab 4.3.
#
# **Tasks**
# - [ ] 1 · Read the design record (5')
# - [ ] 2 · Compute coordination cost and success (6')
# - [ ] 3 · Decide per component (7')
# - [ ] 4 · Write the review (5')
# - [ ] 5 · Prepare a two-minute defence (2')
# - [ ] ✱ Stretch · Name the one experiment that would change your recommendation
#
# AI policy: an assistant may explain a trace or a library call; it does not write the review for you.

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

A, B, B0 = "A single+subagents", "B multi-agent", "B without checker"

# %% [markdown]
# ## 1 · The record (5')
#
# Read it whole. For each claim, write down before you compute: what measurement would support it, and is that
# measurement in the attached data?

# %%
print((N.DATA / "design" / "record.md").read_text(encoding="utf-8"))

# %% [markdown]
# ## 2 · The measurements (6')
#
# ✏️ **Exercise** · `summary(d)`: per design, acceptance, mean tokens, mean coordination tokens, the coordination share
# of all tokens, mean minutes, and tokens per accepted task. Then the difference in acceptance B − A and B without
# checker − B, each with an interval over batches (`N.bootstrap_diff(d, a, b, col="design")`).

# %%
d = pd.read_csv(N.DATA / "design" / "comparison.csv")
d["minutes"] = d.seconds / 60


def summary(d: pd.DataFrame) -> pd.DataFrame:
    # BEGIN SOLUTION
    g = d.groupby("design")
    out = pd.DataFrame({"accepted": g.accepted.mean(), "tokens": g.tokens.mean(),
                        "coordination": g.coordination_tokens.mean(),
                        "minutes": g.minutes.mean(), "tokens_per_accepted": g.tokens.sum() / g.accepted.sum()})
    out["coordination_share"] = out.coordination / out.tokens
    return out.round(3)
    # END SOLUTION


# %%
try:
    s = summary(d)
except NotImplementedError:
    g = d.groupby("design")
    s = pd.DataFrame({"accepted": g.accepted.mean(), "tokens": g.tokens.mean(), "coordination": g.coordination_tokens.mean(),
                      "minutes": g.minutes.mean(), "tokens_per_accepted": g.tokens.sum() / g.accepted.sum()})
    s["coordination_share"] = s.coordination / s.tokens
print(s.round(3).T)
b_vs_a = N.bootstrap_diff(d, A, B, col="design")
checker = N.bootstrap_diff(d, B, B0, col="design")
print("acceptance, B minus A:", b_vs_a, "| removing B's checker:", checker)

# %% [markdown]
# ## 3 · Claim by claim, component by component (7')
#
# ✏️ **Exercise** · For each of the five claims, a verdict, **supported**, **not supported** or **not measured**, and
# the number behind it. Then a keep, simplify or remove call for each part of design B: the peer board with five
# agents, the checker, the shared memory.

# %%
try:
    # BEGIN SOLUTION
    verdicts = pd.DataFrame([
        ("1 B is more accurate", "not supported",
         f"B minus A {b_vs_a[0]:+.2f}, interval {b_vs_a[1]:+.2f} to {b_vs_a[2]:+.2f}"),
        ("2 coordination overhead is small", "not supported",
         f"{s.loc[B, 'coordination_share']:.0%} of B's tokens; {s.loc[B, 'coordination'] / s.loc[A, 'coordination']:.0f}x A's"),
        ("3 the checker is essential", "supported",
         f"removing it {checker[0]:+.2f}, interval {checker[1]:+.2f} to {checker[2]:+.2f}"),
        ("4 B is faster", "supported",
         f"{s.loc[B, 'minutes']:.1f} against {s.loc[A, 'minutes']:.1f} minutes per run"),
        ("5 shared memory prevents duplicated work", "not measured", "no variant without the shared memory"),
    ], columns=["claim", "verdict", "evidence"])
    calls = {"peer board with five agents": "remove: no measured gain, about three times the tokens per accepted task",
             "checker": "keep, as the evaluator of design A",
             "shared memory": "do not adopt until measured: add a variant without it"}
    print(verdicts.to_string(index=False))
    for k, v in calls.items():
        print(f"- {k}: {v}")
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## 4 · The review (5')
#
# ✏️ Write the review for the unit head: the recommendation first, then the evidence per claim, then what is not known.
# Six to ten lines. Write it to `artifacts/D4_4/review.md`.

# %%
work = N.lab_dir("D4_4")
try:
    # BEGIN SOLUTION
    review = f"""# Review of the subject-heading design record (cataloguing lead, 2026-11-05)

**Recommendation.** Do not adopt design B. Adopt design A, with B's checker as its evaluator.

- Accuracy: B is not shown to be more accurate ({b_vs_a[0]:+.2f}, interval {b_vs_a[1]:+.2f} to {b_vs_a[2]:+.2f}, ten batches, five trials).
- Cost: B spends {s.loc[B, 'tokens_per_accepted']:,.0f} tokens per accepted batch against A's {s.loc[A, 'tokens_per_accepted']:,.0f}; {s.loc[B, 'coordination_share']:.0%} of B's tokens are coordination.
- Speed: B is faster ({s.loc[B, 'minutes']:.1f} against {s.loc[A, 'minutes']:.1f} minutes); batches run overnight, so time is not the constraint.
- The checker pays: removing it changes acceptance by {checker[0]:+.2f} ({checker[1]:+.2f} to {checker[2]:+.2f}).
- Not known: whether the shared memory does anything; no run without it was made. One model only; synthetic batches.
"""
    (work / "review.md").write_text(review, encoding="utf-8")
    print(review)
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## 5 · Two minutes (2')
#
# ✏️ Three sentences you would say to the cataloguing lead and the unit head: the decision, the one number that carries it, and what would
# change your mind. The capstone panel asks the same of your own harness.

# %%
try:
    # BEGIN SOLUTION
    print("Keep the single agent with subagents and move the checker into it. "
          f"Design B costs about {s.loc[B, 'tokens_per_accepted'] / s.loc[A, 'tokens_per_accepted']:.1f} times the tokens per accepted batch "
          "for no measured gain in accuracy. A run that shows B more accurate by more than its interval, on more batches, would reopen it.")
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## ✱ Stretch · The experiment that would change the recommendation
#
# Name one experiment, with its variants, tasks and trials, and the result that would make you recommend design B.
# How many runs does it need, and how many tokens at the rates measured here?

# %%
try:
    # BEGIN SOLUTION
    runs_each = 30 * 3
    need = runs_each * (s.loc[A, "tokens"] + 2 * s.loc[B, "tokens"])
    print(f"Design A, design B and design B without its shared memory, on 30 batches x 3 trials: {3 * runs_each} runs, "
          f"about {need / 1e6:.1f} million tokens at the measured rates (B without memory counted at B's rate). "
          "B would be recommended if its acceptance exceeded A's with the whole interval above zero, by enough to pay "
          "for its extra tokens per accepted batch.")
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## Checkpoint
#
# 1. A claim with no variant that removes the part it is about: what is your verdict?
#    <details><summary>Answer</summary>Not measured: neither supported nor refuted.</details>
# 2. B is faster and not more accurate. When would speed decide?
#    <details><summary>Answer</summary>When a person waits for the result; the unit's batches run overnight.</details>
# 3. Why keep the checker when rejecting design B?
#    <details><summary>Answer</summary>Its measured effect is large; it is a component, not a reason for five agents.</details>
#
# **Carry forward.** Tomorrow the panel removes one component of your capstone harness: predict the effect before the
# rerun, the way this review predicts from measurements.
