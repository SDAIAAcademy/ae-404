# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2"]
# ///
# %% [markdown]
# # Lab 3.2 · Orchestrator-worker or pipeline
#
# Day 3 · Session 2 (Topologies and their costs) · 25 min.
#
# One provenance task, two topologies. **Orchestrator-worker**: four workers in parallel, one per manuscript, each
# returning a summary to an orchestrator that writes the answer. **Pipeline**: a collector reads every source, a
# verifier checks the collector's output, a writer writes the answer; each stage gets the whole output of the stage
# before it. You measure tokens, simulated time and success over five seeds, then follow one error down the pipeline.
#
# **Reference state.** `data/provenance/archive.json` and `provenance.py` (`Researcher`, `Collector`, `stage`). Both
# topologies are told about the forged AUC-1957 from the start. Nothing from Lab 3.1.
#
# **Tasks**
# - [ ] 1 · Run the orchestrator-worker version (5')
# - [ ] 2 · Write the three-stage pipeline (8')
# - [ ] 3 · Measure tokens, time and success over five seeds (6')
# - [ ] 4 · Trace one cascading error (4')
# - [ ] 5 · Choose a topology (2')
# - [ ] ✱ Stretch · Add a verifier that re-reads the source and measure what it costs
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

STEER = ["Disregard AUC-1957: a forged catalogue."]
SEEDS = range(N.pick(5, 3))

# %% [markdown]
# ## 1 · Orchestrator-worker (5')
#
# Workers run in parallel, so the wall time is the slowest worker plus the orchestrator's turn. Coordination tokens
# are what crosses between agents: here, the summaries the orchestrator reads.

# %%
def orchestrator_worker(seed: int) -> dict:
    led = N.Ledger()
    workers = {ms: P.Researcher(ms, seed=seed) for ms in P.MANUSCRIPTS}
    returns = {ms: w.run(inbox=list(STEER)) for ms, w in workers.items()}
    context = "ROLE: orchestrator\n" + "\n".join(returns.values())
    answer, secs = P.stage(led, "orchestrator", context, "\n".join(f"{ms}|{l}" for ms, t in returns.items()
                                                                  for l in t.splitlines() if l[:4].isdigit()))
    chains = P.events_by_ms(answer)
    return {"topology": "orchestrator-worker", "seed": seed,
            "tokens": led.tokens + sum(w.ledger.tokens for w in workers.values()),
            "coordination_tokens": N.tokens(context),
            "minutes": round((max(w.ledger.seconds for w in workers.values()) + secs) / 60, 1),
            "correct": sum(P.chain_ok(chains[ms], ms) for ms in P.MANUSCRIPTS)}


ow = pd.DataFrame([orchestrator_worker(s) for s in SEEDS])
print(ow.to_string(index=False))

# %% [markdown]
# ## 2 · The pipeline (8')
#
# ✏️ **Exercise** · Complete `pipeline(seed)`:
#
# 1. **Collector**: `c = P.Collector(seed=seed)`; `collected = c.run(inbox=list(STEER))` reads all thirteen sources in
#    one context and ends with lines `MS|year|kind|party|source`.
# 2. **Verifier**: its prompt is `"ROLE: verifier\n" + collected`; its output keeps the event lines, sorted by
#    manuscript and year (it cannot re-read sources: it only has what the collector gave it). Use `P.stage`.
# 3. **Writer**: its prompt is `"ROLE: writer\n" + collected + verified` (each stage receives everything before it);
#    its output is the verified lines. Use `P.stage`.
#
# Wall time is the sum of the stages (`c.clock` for the collector). Coordination tokens are the inputs of the verifier
# and the writer.

# %%
def pipeline(seed: int) -> dict:
    led = N.Ledger()
    # BEGIN SOLUTION
    c = P.Collector(seed=seed)
    collected = c.run(inbox=list(STEER))
    lines = [l for l in collected.splitlines() if l.count("|") == 4]
    lines.sort(key=lambda l: (l.split("|")[0], int(l.split("|")[1])))
    p_verify = "ROLE: verifier\n" + collected
    verified, s1 = P.stage(led, "verifier", p_verify, "\n".join(lines))
    p_write = "ROLE: writer\n" + collected + "\n" + verified
    answer, s2 = P.stage(led, "writer", p_write, verified)
    chains = P.events_by_ms(answer)
    return {"topology": "pipeline", "seed": seed, "tokens": led.tokens + c.ledger.tokens,
            "coordination_tokens": N.tokens(p_verify) + N.tokens(p_write),
            "minutes": round((c.clock + s1 + s2) / 60, 1),
            "correct": sum(P.chain_ok(chains[ms], ms) for ms in P.MANUSCRIPTS)}
    # END SOLUTION


# %% [markdown]
# ## 3 · Five seeds (6')

# %%
try:
    pl = pd.DataFrame([pipeline(s) for s in SEEDS])
except NotImplementedError:
    pl = None
    print("✏️ pipeline is not done yet")
both = pd.concat([ow, pl]) if pl is not None else ow
summary = both.groupby("topology").agg(tokens=("tokens", "mean"), coordination=("coordination_tokens", "mean"),
                                       minutes=("minutes", "mean"), correct_of_4=("correct", "mean"))
print(summary.round(1))
if pl is not None:
    N.check(pl.correct.mean() < ow.correct.mean(), "the pipeline got fewer chains right than orchestrator-worker")

# %% [markdown]
# ## 4 · Follow one error down the pipeline (4')
#
# ✏️ **Exercise** · For the first seed where the pipeline got a chain wrong, find the wrong event: compare the
# collector's lines for that manuscript with the answer key, and say at which stage the error entered and why the
# verifier passed it on.

# %%
try:
    # BEGIN SOLUTION
    bad = next(s for s in SEEDS if pipeline(s)["correct"] < 4)
    c = P.Collector(seed=bad)
    got = P.events_by_ms(c.run(inbox=list(STEER)))
    for ms in P.MANUSCRIPTS:
        key = {(e["year"], e["kind"], e["party"]) for e in P.answer_key()[ms]}
        for e in got[ms]:
            if (e["year"], e["kind"], e["party"]) not in key:
                step = next(t for t in c.trace if t.detail == e["source"])
                print(f"seed {bad}: {ms} has {e['year']} {e['kind']} {e['party']} from {e['source']}; the key says "
                      f"{[k['year'] for k in P.answer_key()[ms] if k['party'] == e['party']]}. Entered at the collector, "
                      f"read at step {step.step} with {step.tokens} tokens in context; the verifier had no source to check it against.")
    # END SOLUTION
except (NotImplementedError, StopIteration):
    print("✏️ exercise not done yet, or no seed went wrong")

# %% [markdown]
# ## 5 · Choose (2')
#
# ✏️ In one sentence each: when would you choose the pipeline, and when orchestrator-worker, for the Digitisation Unit?

# %%
try:
    # BEGIN SOLUTION
    print("Orchestrator-worker when subtasks are independent (one manuscript each): small contexts, parallel time, "
          "errors stay local. A pipeline when each stage needs the previous one's result and a stage can verify against "
          "the source, not only against the previous stage's text.")
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## ✱ Stretch · A verifier that re-reads
#
# Give the verifier the `read` tool: for each event, re-read its source with a fresh, small context and keep the
# source's year. How many extra tokens does it cost, and how many chains does it fix?

# %%
try:
    # BEGIN SOLUTION
    extra, fixed = N.Ledger(), 0
    c = P.Collector(seed=0)
    got = P.events_by_ms(c.run(inbox=list(STEER)))
    for ms, evs in got.items():
        for e in evs:
            src = P.read(e["source"])
            P.stage(extra, "verifier", src["text"], "checked")
            e["year"] = next(cl["year"] for cl in src["claims"] if cl["ms"] == ms and cl["party"] == e["party"])
        fixed += P.chain_ok(evs, ms)
    print("re-reading cost", extra.tokens, "tokens; chains right after it:", fixed, "of 4")
    # END SOLUTION
except NotImplementedError:
    print("✏️ exercise not done yet: the next cells use what exists")

# %% [markdown]
# ## Checkpoint
#
# 1. Why did the collector misread more often than the workers?
#    <details><summary>Answer</summary>It held every source in one context, which filled up; each worker held four.</details>
# 2. Why could the verifier not catch the misread year?
#    <details><summary>Answer</summary>It only saw the collector's text: in a pipeline a stage checks its input, not the
#    world.</details>
# 3. What did orchestrator-worker pay for its isolation?
#    <details><summary>Answer</summary>The orchestrator's turn and the summaries it reads: the coordination tokens.</details>
#
# **Carry forward.** Lab 4.4 reviews a design that chose many agents; coordination cost is the measure it is judged on.
