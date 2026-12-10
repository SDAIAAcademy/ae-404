# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 2.1 · Compaction or reset with a hand-off
#
# Day 2 · Session 1 (Context as a budget) · 25 min.
#
# A B1 session has written ten functions and its log no longer fits stand-in A's window with the next turn. Two ways
# on: **compaction** (the model summarises the history and keeps going on the summary) or a **reset with a hand-off
# file** (the harness writes the state to a file in code, and a fresh context starts from that file). You measure
# what each keeps, against the ten decisions the cataloguing lead and the harness engineer made during the session, and what each costs.
#
# **Reference state.** `data/sessions/b1_long_history.md` (the session log) and `data/sessions/b1_decisions.json`
# (the answer key: the ten decisions). Nothing from Day 1.
#
# **Tasks**
# - [ ] 1 · Measure the history against the window (3')
# - [ ] 2 · Compact with the model and count decisions kept (6')
# - [ ] 3 · Write the hand-off file from the log in code (8')
# - [ ] 4 · Compare tokens and decisions kept (5')
# - [ ] 5 · Choose for stand-in A and stand-in B (3')
# - [ ] ✱ Stretch · Run the compaction with stand-in B and compare what it keeps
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

HISTORY = (N.DATA / "sessions" / "b1_long_history.md").read_text(encoding="utf-8")
DECISIONS = N.read_json(N.DATA / "sessions" / "b1_decisions.json")
REMAINING = ["hijri_to_gregorian", "decade_label"]

# %% [markdown]
# ## 1 · Measure the history against the window (3')
#
# The next generator turn would carry the history plus the specification of the functions still to write.

# %%
window = N.PROFILES["A"]["context_window"]
next_prompt = N.generator_prompt(N.task("B1")["functions"], history=HISTORY, code="")
print("history:", N.tokens(HISTORY), "tokens | next prompt:", N.tokens(next_prompt), "tokens | window:", window)
print(HISTORY[:600])
N.check(N.tokens(next_prompt) > window, "the next turn no longer fits stand-in A's window")

# %% [markdown]
# ## 2 · Compact with the model (6')
#
# ✏️ **Exercise** · `compact(history, model)` sends `"ROLE: summariser\n" + history` to the model and returns its summary.
# `decisions_kept(text)` counts how many of the ten decisions appear word for word in a text.

# %%
def compact(history: str, model) -> str:
    # BEGIN SOLUTION
    return model.complete("summariser", "ROLE: summariser\n" + history, key="compact")
    # END SOLUTION


def decisions_kept(text: str) -> int:
    # BEGIN SOLUTION
    return sum(d in text for d in DECISIONS)
    # END SOLUTION


# %%
try:
    summary = compact(HISTORY, N.get_model("A", trial=0))
    kept_c = decisions_kept(summary)
except NotImplementedError:
    ref = N.reference("d2_1_compaction")
    summary, kept_c = ref["summary"], ref["decisions_kept"]
print(summary)
print("decisions kept by compaction:", kept_c, "of", len(DECISIONS))
N.check(kept_c < len(DECISIONS), "compaction dropped at least one decision", model=True)

# %% [markdown]
# ## 3 · The hand-off file, written in code (8')
#
# ✏️ **Exercise** · `handoff_from_log(history)` builds the hand-off without a model: every `DONE:` function, every
# `DECISION:` line word for word, and the `NEXT:` line, under three headings. Code cannot paraphrase, so it cannot drop
# a decision; the risk moves to whether the log recorded it.

# %%
def handoff_from_log(history: str) -> str:
    # BEGIN SOLUTION
    lines = history.splitlines()
    done = [l.split()[1] for l in lines if l.startswith("DONE:")]
    decisions = [l for l in lines if l.startswith("DECISION:")]
    nxt = [l for l in lines if l.startswith("NEXT:")]
    return ("# Hand-off: B1\n\n## Done\n" + "".join(f"- {d}\n" for d in done)
            + "\n## Decisions\n" + "".join(f"- {d}\n" for d in decisions)
            + "\n## Next\n" + "".join(f"- {n}\n" for n in nxt))
    # END SOLUTION


# %%
try:
    handoff = handoff_from_log(HISTORY)
except NotImplementedError:
    handoff = "# Hand-off: B1 (reference)\n\n## Decisions\n" + "".join(f"- {d}\n" for d in DECISIONS)
out = N.lab_dir("D2_1") / "handoff.md"
out.write_text(handoff, encoding="utf-8")
print(handoff)
try:
    kept_h = decisions_kept(handoff)
except NotImplementedError:
    kept_h = sum(d in handoff for d in DECISIONS)
N.check(kept_h == len(DECISIONS), "the hand-off keeps every decision")

# %% [markdown]
# ## 4 · Compare (5')
#
# ✏️ **Exercise** · Build a table with one row per approach: tokens of what the next context starts from, decisions
# kept, whether the next step is named, and whether the done list is complete (ten functions).

# %%
try:
    # BEGIN SOLUTION
    def row(name, text):
        return {"approach": name, "tokens": N.tokens(text), "decisions_kept": decisions_kept(text),
                "next_named": "hijri_to_gregorian" in text,
                "done_complete": all(f in text for f in N.task("B1")["functions"][:10])}
    table = pd.DataFrame([row("full history", HISTORY), row("compaction (A)", summary), row("reset + hand-off", handoff)])
    # END SOLUTION
    print(table.to_string(index=False))
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# 🔍 **Look at** which decisions the summary dropped. Which of them would cause a wrong function later in the run (think
# of `decade_label` and the 1300 AH rule)? A decision lost in a summary is a bug that appears two hours later.

# %%
print("\n".join(d for d in DECISIONS if d not in summary))

# %% [markdown]
# ## 5 · Choose (3')
#
# ✏️ Stand-in A tends to wrap up early as its window fills; stand-in B has a twenty times larger window and rarely
# does. For each, choose compaction or reset with a hand-off, in one sentence with the reason.

# %%
try:
    # BEGIN SOLUTION
    choice = {"A": "reset with a hand-off: a fresh context removes the early wrap-up, and the file keeps every decision",
              "B": "compaction is acceptable if the decisions also go to a file; a reset adds calls it may not need"}
    # END SOLUTION
    print(choice)
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## ✱ Stretch · Compaction on stand-in B

# %%
try:
    # BEGIN SOLUTION
    sb = compact(HISTORY, N.get_model("B", trial=0))
    print("stand-in B keeps", decisions_kept(sb), "of", len(DECISIONS), "decisions in", N.tokens(sb), "tokens")
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## Checkpoint
#
# 1. What does a reset give the next context that compaction does not?
#    <details><summary>Answer</summary>A clean slate: nothing of the old context, so no pressure from a nearly full
#    window, and only the state the hand-off file records.</details>
# 2. Where can a reset with a hand-off still lose a decision?
#    <details><summary>Answer</summary>When the log never recorded it: the hand-off is only as complete as what the
#    harness wrote down.</details>
# 3. Why keep the full log even after a reset?
#    <details><summary>Answer</summary>The log is the session's record outside the window; Day 3 resumes from it.</details>
#
# **Carry forward.** `run_harness(..., components=("reset", ...))` writes a hand-off like yours after every function.
