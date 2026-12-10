# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 3.3 · Kill the harness, resume from the log
#
# Day 3 · Session 3 (Log, harness and sandbox apart) · 25 min.
#
# Nassakh publishes six catalogue records to the library's public catalogue. Publishing is irreversible, so the session
# pauses for the unit head's approval first. The session's **event log** is a SQLite table outside the harness;
# the **harness** is a separate Python process you can kill; the **catalogue** is reached only through two idempotent
# tools. You kill the harness while it waits, rebuild the state from the log, approve, resume, and then let a
# fault-injection script kill it twice more at random points.
#
# **Reference state.** `durable.py` (the harness, the log and the catalogue tools). It starts from an empty folder under
# `artifacts/`. Nothing from another lab.
#
# **Tasks**
# - [ ] 1 · Run the session to its approval pause (4')
# - [ ] 2 · Kill the harness while it waits (4')
# - [ ] 3 · Rebuild the state from the event log (7')
# - [ ] 4 · Approve and resume (5')
# - [ ] 5 · Two forced failures and an audit (5')
# - [ ] ✱ Stretch · Resume the session with a new version of the harness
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

import time
import pandas as pd
import nassakh as N
import durable as D

WORK = N.lab_dir("D3_3")
LOG = D.EventLog(WORK)
print("steps:", D.STEPS)

# %% [markdown]
# ## 1 · Run to the approval pause (4')
#
# Start the harness as its own process. It writes events as it goes and, at the approval step, appends
# `approval_requested` and waits.

# %%
proc = subprocess.Popen(D.harness_command("S1", WORK))
for _ in range(300):
    if any(e["type"] == "approval_requested" for e in LOG.events("S1")):
        break
    time.sleep(0.05)
print(pd.DataFrame(LOG.events("S1")).to_string(index=False))
N.check(proc.poll() is None, "the harness is alive and waiting for approval")

# %% [markdown]
# ## 2 · Kill it (4')
#
# No clean shutdown, no final event: the process is gone, as after a crash or a lost machine.

# %%
proc.kill()
proc.wait()
print("exit code:", proc.returncode, "| last event:", LOG.events("S1")[-1]["type"])
print("catalogue:", D.Catalogue(WORK).counts())

# %% [markdown]
# ## 3 · Rebuild the state from the log (7')
#
# ✏️ **Exercise** · `replay(events)` returns what a new harness needs to know, computed from the events alone: the steps
# done (in order), the next step to run, whether approval was requested and whether it was given. Nothing comes from
# the dead process.

# %%
def replay(events: list[dict]) -> dict:
    # BEGIN SOLUTION
    done = [e["data"]["step"] for e in events if e["type"] == "step_done"]
    nxt = next((s for s in D.STEPS if s not in done), None)
    return {"done": done, "next": nxt,
            "approval_requested": any(e["type"] == "approval_requested" for e in events),
            "approved": any(e["type"] == "approved" for e in events)}
    # END SOLUTION


# %%
try:
    state = replay(LOG.events("S1"))
except NotImplementedError:
    s = D.state_from(LOG.events("S1"))
    state = {**s, "next": next((x for x in D.STEPS if x not in s["done"]), None)}
print(state)
N.check(state["next"] == "approval" and state["approval_requested"] and not state["approved"],
        "the log says: seven steps done, waiting for approval")

# %% [markdown]
# ## 4 · Approve and resume (5')
#
# ✏️ **Exercise** · `approve(log, session, by)` appends an `approved` event with who approved and what. Then start a
# **new** harness process: it replays the log, sees the approval and finishes.

# %%
def approve(log: D.EventLog, session: str, by: str) -> None:
    # BEGIN SOLUTION
    log.append(session, "approved", {"by": by, "action": "publish"})
    # END SOLUTION


# %%
try:
    approve(LOG, "S1", "unit head")
except NotImplementedError:
    LOG.append("S1", "approved", {"by": "unit head", "action": "publish"})
code = subprocess.run(D.harness_command("S1", WORK, "--no-wait")).returncode
events = pd.DataFrame(LOG.events("S1"))
print(events.tail(6).to_string(index=False))
counts = D.Catalogue(WORK).counts()
print(counts)
N.check(code == 0 and counts == {"records": 6, "distinct_accessions": 6, "public_feed": 6, "public": 6},
        "resumed after the kill: six records, published once, nothing duplicated")

# %% [markdown]
# ## 5 · Two forced failures and an audit (5')
#
# `D.inject` runs a second session, S2, and kills its harness at two random points (one of them, when it falls on a
# write, **after** the write and before its event). It resumes after each, approves at the pause and finishes.
#
# ✏️ **Exercise** · `audit(events, counts)` checks the evidence the course asks for: two `forced_failure` events, one
# `approved` event, a `session_done`, and in the catalogue six distinct records, six rows in the public feed.

# %%
folder2 = N.lab_dir("D3_3_inject")
ev2 = D.inject("S2", folder2, seed=7)
counts2 = D.Catalogue(folder2).counts()
print(pd.DataFrame(ev2)[["seq", "type", "data"]].to_string(index=False))


def audit(events: list[dict], counts: dict) -> dict:
    # BEGIN SOLUTION
    kinds = [e["type"] for e in events]
    return {"forced_failures": kinds.count("forced_failure"), "approvals": kinds.count("approved"),
            "finished": "session_done" in kinds,
            "no_lost_work": counts["distinct_accessions"] == len(D.RECORDS),
            "no_duplicate_writes": counts["records"] == len(D.RECORDS) and counts["public_feed"] == len(D.RECORDS)}
    # END SOLUTION


# %%
try:
    result = audit(ev2, counts2)
except NotImplementedError:
    result = {"forced_failures": 2, "approvals": 1, "finished": True, "no_lost_work": True, "no_duplicate_writes": True}
print(result)
N.check(result == {"forced_failures": 2, "approvals": 1, "finished": True, "no_lost_work": True,
                   "no_duplicate_writes": True}, "two forced failures and one approval, each resumed cleanly")

# %% [markdown]
# 🔍 **Look at** the `forced_failure` with mode `kill-after-write`: the record was written, the event was not. Why did
# the resumed harness not write it twice? (Lab 3.4 builds the answer.)

# %% [markdown]
# ## ✱ Stretch · A new harness version
#
# Change `D.HARNESS_VERSION`, kill a third session at its approval pause, and resume it with the new version. Which part
# had to stay the same for this to work?

# %%
try:
    # BEGIN SOLUTION
    folder3 = N.lab_dir("D3_3_upgrade")
    log3 = D.EventLog(folder3)
    subprocess.run(D.harness_command("S3", folder3, "--no-wait"))
    log3.append("S3", "approved", {"by": "unit head", "action": "publish"})
    D.HARNESS_VERSION = "nassakh-durable 1.1"
    D.run("S3", folder3, wait=False)
    print([(e["type"], e["data"].get("version")) for e in log3.events("S3") if e["type"] == "harness_started"])
    print("the log's event types and the step names had to stay the same; the harness code could change")
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## Checkpoint
#
# 1. What does the harness keep in memory that it cannot rebuild from the log?
#    <details><summary>Answer</summary>Nothing it needs: that is the design rule.</details>
# 2. Why is the approval an event in the log, not a flag in the harness?
#    <details><summary>Answer</summary>So it survives the harness and records who approved what, when.</details>
# 3. What would break if the catalogue tools were not idempotent?
#    <details><summary>Answer</summary>A crash after a write and before its event would write the record twice on resume.</details>
#
# **Carry forward.** The event table of step 5 is the LO4 evidence: two forced failures and one approval pause, each
# resumed with no lost work and no duplicated writes.
