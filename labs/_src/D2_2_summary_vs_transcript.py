# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 2.2 · Summaries, not transcripts
#
# Day 2 · Session 2 (Subagents for isolation) · 25 min.
#
# The provenance researcher needs the ownership chains of four manuscripts, MS-11 to MS-14. An orchestrator gives each manuscript to
# a researcher subagent with two tools, `search` and `read`. You measure the orchestrator's context after each
# subagent returns, once when subagents return their whole transcript and once when they return a summary, and check
# that the summary kept what the answer needs.
#
# **Reference state.** `data/provenance/archive.json` (thirteen sources and the answer key) and `provenance.py` (the
# researcher). Nothing from Lab 2.1.
#
# **Tasks**
# - [ ] 1 · Run one subagent and read its transcript (4')
# - [ ] 2 · Orchestrate with transcript returns (6')
# - [ ] 3 · Orchestrate with summary returns (6')
# - [ ] 4 · Check the chains against the answer key (5')
# - [ ] 5 · Decide what the summary must carry (4')
# - [ ] ✱ Stretch · Return a file reference instead of a summary and measure again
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
import provenance as P

TASK = "ROLE: orchestrator\nTask: the ownership chain of MS-11 to MS-14.\n"

# %% [markdown]
# ## 1 · One subagent, one transcript (4')

# %%
r = P.Researcher("MS-11", mode="transcript")
transcript = r.run()
print("sources read:", P.search("MS-11"))
print("transcript:", N.tokens(transcript), "tokens; the subagent spent", r.ledger.tokens, "tokens over", r.ledger.calls, "steps")
print(transcript[:700])

# %% [markdown]
# ## 2 and 3 · The orchestrator's context per step (12')
#
# ✏️ **Exercise** · `orchestrate(mode)`: start from `TASK`, run a `P.Researcher(ms, mode=mode)` for each manuscript in
# `P.MANUSCRIPTS`, append what it returns to the orchestrator's context, and record one row per step with `step`,
# `ms` and `context_tokens`. Return the rows and a dict `{ms: what that subagent returned}`.

# %%
def orchestrate(mode: str) -> tuple[list[dict], dict]:
    context, rows, returns = TASK, [], {}
    # BEGIN SOLUTION
    for k, ms in enumerate(P.MANUSCRIPTS, 1):
        returns[ms] = P.Researcher(ms, mode=mode).run()
        context += "\n" + returns[ms]
        rows.append({"step": k, "ms": ms, "context_tokens": N.tokens(context)})
    # END SOLUTION
    return rows, returns


# %%
try:
    rows_t, ret_t = orchestrate("transcript")
    rows_s, ret_s = orchestrate("summary")
except NotImplementedError:
    rows_t, rows_s = N.reference("d2_2_transcript"), N.reference("d2_2_summary")
    ret_t = ret_s = {ms: P.Researcher(ms, mode="summary").run() for ms in P.MANUSCRIPTS}
ctx = pd.DataFrame(rows_t)[["step", "ms"]]
ctx["transcript"] = [r["context_tokens"] for r in rows_t]
ctx["summary"] = [r["context_tokens"] for r in rows_s]
ctx["ratio"] = (ctx.transcript / ctx.summary).round(1)
print(ctx.to_string(index=False))
N.check(ctx.summary.iloc[-1] * 5 < ctx.transcript.iloc[-1], "summaries keep the orchestrator's context at least five times smaller")

# %% [markdown]
# ## 4 · Check the chains (5')
#
# ✏️ **Exercise** · `chains_ok(returns)`: for each manuscript, parse the events from what its subagent returned
# (`P.parse_events`) and compare with the answer key (`P.chain_ok`). Then the provenance researcher tells you that AUC-1957 is a forgery:
# drop every event whose source is AUC-1957 and check again. Which return type made that possible without rerunning?

# %%
def chains_ok(returns: dict, drop_sources: tuple = ()) -> dict:
    # BEGIN SOLUTION
    out = {}
    for ms, text in returns.items():
        events = [e for e in P.parse_events(text) if e["source"] not in drop_sources]
        out[ms] = P.chain_ok(events, ms)
    return out
    # END SOLUTION


# %%
try:
    before, after = chains_ok(ret_s), chains_ok(ret_s, drop_sources=("AUC-1957",))
except NotImplementedError:
    before = {ms: P.chain_ok(P.parse_events(t), ms) for ms, t in ret_s.items()}
    after = {ms: P.chain_ok([e for e in P.parse_events(t) if e["source"] != "AUC-1957"], ms) for ms, t in ret_s.items()}
print(pd.DataFrame({"before": before, "after dropping AUC-1957": after}))
N.check(not before["MS-13"] and all(after.values()), "only the forged source kept MS-13 from its true chain")

# %% [markdown]
# ## 5 · What a summary must carry (4')
#
# ✏️ Write `MUST_CARRY`: the fields every summary line needs so that the orchestrator can check and correct the answer
# without the transcript. Then check that every event line of every summary carries them.

# %%
try:
    # BEGIN SOLUTION
    MUST_CARRY = ["year", "kind", "party", "source id"]
    # END SOLUTION
except NotImplementedError:
    MUST_CARRY = ["year", "kind", "party", "source id"]
lines = [l for t in ret_s.values() for l in t.splitlines() if l[:4].isdigit()]
N.check(all(len(l.split("|")) == len(MUST_CARRY) for l in lines), f"every summary line carries {', '.join(MUST_CARRY)}")

# %% [markdown]
# ## ✱ Stretch · A file reference
#
# Let each subagent write its transcript to `artifacts/D2_2/<ms>.md` and return one line: the path and its event count.
# How small is the orchestrator's context now, and what must it do to check a chain?

# %%
try:
    # BEGIN SOLUTION
    d = N.lab_dir("D2_2")
    context = TASK
    for ms in P.MANUSCRIPTS:
        t = P.Researcher(ms, mode="transcript").run()
        (d / f"{ms}.md").write_text(t, encoding="utf-8")
        context += f"\n{ms}: artifacts/D2_2/{ms}.md, {len(P.parse_events(t))} events"
    print("orchestrator context with references:", N.tokens(context), "tokens")
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## Checkpoint
#
# 1. Why does the transcript-return orchestrator's context grow so much faster?
#    <details><summary>Answer</summary>It receives every source text each subagent read; the summary sends only the
#    events, which is what the orchestrator needs.</details>
# 2. Why does each summary line carry the source id?
#    <details><summary>Answer</summary>So a fact can be traced and, when a source turns out to be forged, removed without
#    running the subagents again.</details>
# 3. What does a summary lose that a transcript keeps?
#    <details><summary>Answer</summary>The evidence for each claim: wording, context, what was read and not used. Keep it
#    in a file the orchestrator can open if it must.</details>
#
# **Carry forward.** Lab 3.1 runs the same subagents in parallel and steers one of them away from AUC-1957 while it runs.
