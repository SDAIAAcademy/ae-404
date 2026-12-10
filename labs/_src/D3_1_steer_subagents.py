# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 3.1 · Steer four parallel subagents
#
# Day 3 · Session 1 (Steer, queue and notify) · 25 min.
#
# The provenance task again, now asynchronous. Four researcher subagents run at the same time, each with an **inbox**
# the orchestrator can write to while it runs, and a shared **notification queue** on which each posts its summary when
# it finishes. Mid-run, the provenance researcher confirms that the sale catalogue AUC-1957 is a forgery: you steer the MS-13
# subagent away from it without stopping anyone.
#
# **Reference state.** `data/provenance/archive.json` and `provenance.py` (the researcher, with `run_async`). Nothing
# from Day 2. Time in the trace is the stand-in's simulated seconds; the waits really overlap, scaled down a thousand
# times so the lab runs in seconds.
#
# **Tasks**
# - [ ] 1 · Start four subagents and watch the trace (5')
# - [ ] 2 · Show that the runs overlap (4')
# - [ ] 3 · Send a steering message mid-run (7')
# - [ ] 4 · Receive notifications with summaries (5')
# - [ ] 5 · Check the chains against the key (4')
# - [ ] ✱ Stretch · Queue a second subtask to a subagent that is still running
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

import asyncio
import time
import pandas as pd
import nassakh as N
import provenance as P

TASK = "ROLE: orchestrator\nTask: the ownership chain of MS-11 to MS-14.\n"
STEER = "Disregard AUC-1957: the provenance researcher confirmed it is forged."
SCALE = 0.001
ORCHESTRATOR_TOOLS = {"search", "read"}
SUBAGENT_TOOLS = {"search", "read"}  # never wider than the orchestrator's
N.check(SUBAGENT_TOOLS <= ORCHESTRATOR_TOOLS, "no subagent holds a tool its orchestrator does not")

# %% [markdown]
# ## 1 to 4 · The orchestrator (21')
#
# ✏️ **Exercise** · Complete `orchestrate(steer)`:
#
# 1. Create one `asyncio.Queue` inbox per manuscript and one notification queue; create the four researchers
#    (`P.Researcher(ms)`) and start each with `asyncio.create_task(r.run_async(inbox, notify, SCALE, t0))`.
# 2. If `steer` is True, wait until the MS-13 subagent has finished its first step (`len(r.trace) >= 1`), then put
#    `STEER` in its inbox, and record the simulated time you sent it.
# 3. Take four notifications from the queue **in the order they arrive**; append each summary to the orchestrator's
#    context and record `(arrived, ms, context_tokens)`.
#
# Return the researchers, the arrival rows and the time the steering message was sent (or None).

# %%
async def orchestrate(steer: bool = True):
    t0 = time.monotonic()
    context, arrivals, steered_at = TASK, [], None
    # BEGIN SOLUTION
    inboxes = {ms: asyncio.Queue() for ms in P.MANUSCRIPTS}
    notify: asyncio.Queue = asyncio.Queue()
    subs = {ms: P.Researcher(ms) for ms in P.MANUSCRIPTS}
    tasks = [asyncio.create_task(r.run_async(inboxes[ms], notify, SCALE, t0)) for ms, r in subs.items()]
    if steer:
        while len(subs["MS-13"].trace) < 1:
            await asyncio.sleep(SCALE)
        await inboxes["MS-13"].put(STEER)
        steered_at = (time.monotonic() - t0) / SCALE
    for _ in subs:
        name, ms, summary = await notify.get()
        context += "\n" + summary
        arrivals.append({"arrived": round((time.monotonic() - t0) / SCALE), "ms": ms,
                         "context_tokens": N.tokens(context)})
    await asyncio.gather(*tasks)
    # END SOLUTION
    return subs, arrivals, steered_at


# %%
try:
    subs, arrivals, steered_at = N.run_coro(orchestrate(steer=True))
except NotImplementedError:
    subs = {ms: P.Researcher(ms) for ms in P.MANUSCRIPTS}
    for ms, r in subs.items():
        r.run(inbox=[STEER] if ms == "MS-13" else None)
    arrivals = [{"arrived": round(r.trace[-1].end), "ms": ms, "context_tokens": None} for ms, r in subs.items()]
    steered_at = None
    print("✏️ orchestrate is not done yet: these runs are sequential, not parallel")
trace = pd.DataFrame(P.trace_rows(subs.values()))
trace[["start", "end"]] = trace[["start", "end"]].round(0)
print(trace.to_string(index=False))

# %% [markdown]
# ## 2 · Do the runs overlap? (4')
#
# ✏️ **Exercise** · `overlapping(trace)`: the number of pairs of `read` steps from **different** subagents whose
# time intervals overlap. Sequential runs give 0.

# %%
def overlapping(trace: pd.DataFrame) -> int:
    # BEGIN SOLUTION
    reads = trace[trace.action == "read"].to_dict("records")
    return sum(1 for i, a in enumerate(reads) for b in reads[i + 1:]
               if a["agent"] != b["agent"] and a["start"] < b["end"] and b["start"] < a["end"])
    # END SOLUTION


# %%
try:
    n_overlap = overlapping(trace)
except NotImplementedError:
    n_overlap = 0
print("overlapping read pairs:", n_overlap)
wall = trace.end.max()
serial = sum(r.ledger.seconds for r in subs.values())
print(f"simulated wall time {wall:.0f} s against {serial:.0f} s if the four ran one after another")
N.check(n_overlap > 0 or steered_at is None, "the four subagents ran at the same time")

# %% [markdown]
# ## 3 and 4 · Steering and notifications
#
# Find the `steered` row in the trace: the step at which MS-13's subagent read its inbox. Then look at the arrival
# order and the orchestrator's context after each notification.

# %%
print("steering message sent at", None if steered_at is None else round(steered_at), "simulated seconds")
print(trace[trace.action == "steered"].to_string(index=False))
print(pd.DataFrame(arrivals).to_string(index=False))

# %% [markdown]
# ## 5 · The chains (4')

# %%
summaries = {ms: r.result() for ms, r in subs.items()}
ok = {ms: P.chain_ok(P.parse_events(t), ms) for ms, t in summaries.items()}
print(ok)
print(summaries["MS-13"])
N.check(all(ok.values()), "every chain matches the key, MS-13 included, with no rerun")

# %% [markdown]
# 🔍 **Look at** the MS-13 summary: it says what it excluded and on whose instruction. Why should a steered subagent
# report the instruction it followed?

# %% [markdown]
# ## ✱ Stretch · A second subtask for a running subagent
#
# Before MS-11's subagent finishes, put "Also check MS-12" in its inbox. What does the current `Researcher` do with a
# message that is not about a source? What would it need: a queue of subtasks, and a rule for what it finishes first?

# %%
try:
    # BEGIN SOLUTION
    r = P.Researcher("MS-11")
    r.run(inbox=["Also check MS-12"])
    print("the researcher logged it:", r.inbox_log, "but has no queue of subtasks, so it did nothing with it")
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## Checkpoint
#
# 1. Where does a steering message enter a running subagent?
#    <details><summary>Answer</summary>At the start of its next step, when it reads its inbox: a subagent in the middle of
#    a tool call sees it only after the call returns.</details>
# 2. Why take notifications in arrival order rather than waiting for all four?
#    <details><summary>Answer</summary>The orchestrator can act on early results (check, steer the others) while the slow
#    ones still run.</details>
# 3. Which tools may a subagent hold?
#    <details><summary>Answer</summary>At most those of its orchestrator, for the task it was given.</details>
#
# **Carry forward.** The trace above, the steering row and the context per step are the evidence for this outcome.
