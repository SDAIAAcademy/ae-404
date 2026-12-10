---
course: "Harness Engineering for Long-Running and Multi-Agent Systems"
code: "AE-404"
version: "2027.1.0"
deck: "day3"
day: 3
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-404/slides/day3.html"
---

# Harness Engineering for Long-Running and Multi-Agent Systems

## Day 3: Asynchronous, multi-agent and durable

Steer subagents while they run, count coordination cost, and make sessions survive crashes and approval pauses

#### [day3#title] Asynchronous, multi-agent and durable

*SDAIA Academy · Harness Engineering for Long-Running and Multi-Agent Systems*

Day 3: Steer subagents while they run, count coordination cost, and make sessions survive crashes and approval pauses

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-404

#### [day3#agenda] Asynchronous, multi-agent and durable

*Today*

- **Session 1 · Steer, queue and notify**: Run subagents asynchronously, steer one mid-run and take their results as notifications.
- **Session 2 · Topologies and their costs**: Compare orchestrator-worker with a pipeline on tokens, time and success, and follow a cascading error.
- **Session 3 · Log, harness and sandbox apart**: Keep the session's event log outside the harness so a new harness can resume, including at an approval pause.
- **Session 4 · Tools that are safe to retry**: Make a write tool idempotent so a retry after a crash never duplicates a record.

#### [day3#review-day2] A rule that changed

*Review of Day 2*

**Question:** Nassakh's memory holds "3 items per visit" from October and "5 items per visit" from November, both under the same key. A researcher asks the limit. What should the memory layer have done?

- A. Kept both and let retrieval pick the best match
- B. Consolidated to one note per key, the newest winning
- C. Refused the second note at write time
- D. Told the model in the prompt to prefer newer notes

### Session 1: Steer, queue and notify

#### [day3#s1] Steer, queue and notify

*Session 1*

- Run subagents in parallel and show the overlap
- Send a steering message to a running subagent
- Receive summaries as notifications

#### [day3#cannot-steer] A lead agent that waits for its subagents cannot change their course

*Where Day 2 stopped*

- Day 2's orchestrator called each subagent and waited for its return
- A correction that arrives mid-run waits too, or the subagent is restarted
- One slow subagent holds up all the others

> **Reported in practice.** A research system whose lead agent ran subagents synchronously could not steer them; asynchronous execution was named as future work.

#### [day3#inbox-queue] Three channels: an inbox per subagent, one notification queue, the trace

*Steer, queue and notify*

1. **Orchestrator** writes to any inbox at any time
2. **Subagent** reads its inbox at the start of each step
3. **Notification** its summary, posted when it finishes

> **A message is read between steps.** A subagent in the middle of a tool call sees it only when the call returns.

#### [day3#steered-row] Sent at 78 seconds, read at step 3, the forged source skipped at step 4

*Lab 3.1 · the MS-13 subagent*

- 78 s: orchestrator puts "Disregard AUC-1957" in sub-MS-13's inbox
- 125 s · step 3: sub-MS-13 reads its inbox: steered, 357 tokens in context
- 188 s · step 4: skipped AUC-1957, and says so in its summary
- 250 s: last notification: four chains, all match the key, no rerun

#### [day3#overlap] Four subagents finished in a third of the time they would take one after another

*Lab 3.1 · do they overlap?*

| Item | Value |
| --- | --- |
| Parallel, wall time | 250 s |
| One after another | 763 s |

- 19 pairs of reads from different subagents overlapped in time
- Notifications arrived in finishing order: MS-14 and MS-13 first
- The orchestrator's context grew 61, 113, 170, 223 tokens

#### [day3#no-wider] No subagent holds a tool its orchestrator does not

*Responsible use*

- **The rule.** Subagent tools are a subset of the orchestrator's, chosen for the subtask. A researcher that only reads gets `search` and `read`, never `write_record`.
- **Why it matters with steering.** An inbox is a way in. Anything that can write to it can redirect the subagent: the subagent's tools bound what a bad message can do.

#### [day3#checkpoint-1] Where the steering message lands

*Checkpoint*

**Question:** The orchestrator puts a correction in sub-MS-13's inbox while sub-MS-13 is reading a long source. When does sub-MS-13 act on it?

- A. Immediately, in the middle of the read
- B. Only after it finishes and is started again
- C. When the orchestrator reads the notification queue
- D. At the start of its next step, after the read returns

#### [day3#lab-3-1] Steer four parallel subagents

Lab 3.1 · 25 min

Run four parallel subagents on the provenance task, steer one away from a forged source mid-run, and trace context per step.

[D3_1_steer_subagents.ipynb](https://sdaiaacademy.github.io/ae-404/labs/D3_1_steer_subagents.ipynb)

- [ ] Start four subagents and watch the trace (5 min)
- [ ] Show that the runs overlap (4 min)
- [ ] Send a steering message mid-run (7 min)
- [ ] Receive notifications with summaries (5 min)
- [ ] Check the chains against the key (4 min)
- [ ] ✱ Stretch: Queue a second subtask to a subagent that is still running

### Session 2: Topologies and their costs

#### [day3#s2] Topologies and their costs

*Session 2*

- Build a three-stage pipeline
- Measure coordination cost across topologies
- Trace an error that cascades down a pipeline

#### [day3#three-topologies] Who talks to whom decides what a mistake can reach

*Topologies*

- **Orchestrator-worker.** Workers in parallel, each in its own window, returning to one orchestrator. An error stays in one worker's return.
- **Pipeline.** Each stage passes its whole output to the next. An early error reaches every later stage.
- **Peer.** Agents message each other directly. The most flexible, and the hardest to trace and to bound.

#### [day3#topology-numbers] The pipeline spent nearly three times the tokens and got fewer chains right

*Lab 3.2 · five seeds, stand-in A*

|  | Tokens | Coordination tokens | Minutes | Chains right of 4 |
| --- | --- | --- | --- | --- |
| Orchestrator-worker | 8,040 | 237 | 4.6 | 4.0 |
| Pipeline | 21,623 | 4,652 | 16.5 | 2.8 |

Coordination tokens: what crosses between agents. Minutes: simulated wall time.

#### [day3#cascade] A year misread by the collector passed the verifier and reached the answer

*Lab 3.2 · follow one error*

1. **Collector** reads REG-1988 as 1998, late in a full context
2. **Verifier** sorts and checks the collector's lines; has no source
3. **Writer** writes the chain it was given

> **A stage checks its input, not the world.** Re-reading each source cost 1,991 tokens and fixed all four chains (stretch).

#### [day3#choose-topology] Split where the work is independent; chain where a stage can check the source

*Choosing*

- **Orchestrator-worker** when subtasks do not depend on each other: one manuscript each
- **Pipeline** when each stage needs the last one's result, and a verifier with its own access to the source
- **One agent** when every step depends on the previous one, as in building a code module

> **The cost to weigh.** Multi-agent research systems were reported to use about fifteen times the tokens of a chat. The gain must be measured against that.

#### [day3#checkpoint-2] Stages that depend on each other

*Checkpoint*

**Question:** The cataloguing lead designs a three-stage pipeline for subject headings: extract terms, map them to the thesaurus, write the record. The mapper only sees the extractor's output. What is the main risk?

- A. The stages cannot run in parallel
- B. The token count is higher than with one agent
- C. An extraction error reaches the record, because no later stage can check the source
- D. Three stages are too many for one record

#### [day3#lab-3-2] Orchestrator-worker or pipeline

Lab 3.2 · 25 min

Compare orchestrator-worker with a pipeline on the provenance task for tokens, time and success over five seeds.

[D3_2_topologies.ipynb](https://sdaiaacademy.github.io/ae-404/labs/D3_2_topologies.ipynb)

- [ ] Run the orchestrator-worker version (5 min)
- [ ] Write the three-stage pipeline (8 min)
- [ ] Measure tokens, time and success over five seeds (6 min)
- [ ] Trace one cascading error (4 min)
- [ ] Choose a topology (2 min)
- [ ] ✱ Stretch: Add a verifier that re-reads the source and measure what it costs

### Session 3: Log, harness and sandbox apart

#### [day3#s3] Log, harness and sandbox apart

*Session 3*

- Rebuild a session's state from its event log
- Resume a killed harness without lost work
- Pause for a human before an irreversible action

#### [day3#session-harness-sandbox] Keep the session, the loop and the tools in three replaceable parts

*Log, harness and sandbox apart*

- **Session log.** Append-only events in SQLite. Outlives every process.
- **Harness.** The loop. Rebuilds its state from the log; holds nothing it cannot rebuild.
- **Sandbox.** Where actions happen: the catalogue, reached only through tools.

> **If the harness dies**, start a new one with the session id. It reads the log and continues.

#### [day3#durable-steps] Ten steps, one of them a person's approval

*Lab 3.3 · publishing six records*

1. **validate** six records
2. **write × 6** drafts to the catalogue
3. **approval** unit head
4. **publish** irreversible
5. **notify** the unit

> **Publishing cannot be undone.** The harness never runs it without an `approved` event written by a person.

#### [day3#inject-log] Killed twice, paused once, finished with six records and nothing twice

*Lab 3.3 · the fault-injection run, session S2*

- 4: forced_failure at step 2, kill-at: exit 137
- 5: harness_started, resuming after 2 steps
- 7: forced_failure at step 3, kill-after-write: the record written, no event
- 8: harness_started, resuming after 3 steps
- 13 to 15: approval_requested, harness_paused, approved by the unit head
- 20: session_done: 6 records, 6 distinct, 6 in the public feed

#### [day3#replay] The new harness learns everything from the events

*Lab 3.3 · step 3*

```python
# file: Lab 3.3
def replay(events):
    done = [e["data"]["step"] for e in events
            if e["type"] == "step_done"]
    nxt = next((s for s in STEPS if s not in done), None)
    return {"done": done, "next": nxt,
            "approval_requested": ...,
            "approved": ...}
```

- Nothing comes from the dead process
- The step names and event types are the contract; the code may change
- The stretch resumes under version 1.1 of the harness

#### [day3#checkpoint-3] What the harness may keep

*Checkpoint*

**Question:** The harness engineer keeps the approval in a harness variable, not in the log. The harness is killed after the approval, before publishing. What happens on resume?

- A. The approval is lost: the new harness asks for it again
- B. It publishes, because the variable is set
- C. The log is corrupted by the kill
- D. The six draft records are rolled back

#### [day3#lab-3-3] Kill the harness, resume from the log

Lab 3.3 · 25 min

Kill the harness of a supplied durable session at an approval pause and at forced faults, and resume each time from the event log.

[D3_3_resume_from_log.ipynb](https://sdaiaacademy.github.io/ae-404/labs/D3_3_resume_from_log.ipynb)

- [ ] Run the session to its approval pause (4 min)
- [ ] Kill the harness while it waits (4 min)
- [ ] Rebuild the state from the event log (7 min)
- [ ] Approve and resume (5 min)
- [ ] Two forced failures and an audit (5 min)
- [ ] ✱ Stretch: Resume the session with a new version of the harness

### Session 4: Tools that are safe to retry

#### [day3#s4] Tools that are safe to retry

*Session 4*

- Reproduce a duplicate write after a crash
- Add idempotency keys to a write tool
- Compensate an action that half succeeded

#### [day3#lost-answer] When the answer is lost, the caller cannot tell whether the write happened

*At least once*

- harness: write_record(WRQ-2026-0001)
- catalogue: committed: one draft record
- network: connection drops; no answer reaches the harness
- harness: timeout, retries: a second record

#### [day3#idempotency-key] A retry with the same key returns the first answer and writes nothing

*Idempotency keys*

```python
# file: Lab 3.4
db.execute("BEGIN IMMEDIATE")
row = db.execute("SELECT response FROM idempotency"
                 " WHERE key = ?", (key,)).fetchone()
if row:
    db.execute("COMMIT"); return row[0]
response = write_record(db, rec)
db.execute("INSERT INTO idempotency VALUES (?, ?)",
           (key, response))
db.execute("COMMIT")
```

- The record and its key commit together, in one transaction
- Payment interfaces work the same way: the same key returns the saved response

#### [day3#fifty-crashes] 89 duplicates with plain writes, none with keys

*Lab 3.4 · fifty rounds, one lost answer in three*

| Item | Value |
| --- | --- |
| Records meant | 300 |
| Plain writes | 389 |
| Keyed writes | 300 |

- **Where the key comes from.** A fresh `uuid4()` per attempt wrote two rows: the retry looks like a new request. A key from session and step wrote one.

#### [day3#compensate] Undo a half-done action by withdrawing, not by deleting

*Compensation*

- "Add a digitised item" is two actions: write the record, attach the scan
- The scan fails for good: the record must not stay as a live draft
- The compensating action sets it to **withdrawn**, and keeps why

> **A catalogue keeps its history.** A delete erases the evidence of what happened; a withdrawal is itself a record.

#### [day3#checkpoint-4] Where the key comes from

*Checkpoint*

**Question:** Nassakh's write tool generates a new random key each time it is called. The harness retries after a timeout. What happens?

- A. The retry is recognised and nothing is written
- B. The retry fails with a key conflict
- C. The record is written twice, as with no key at all
- D. The write is slower but correct

#### [day3#lab-3-4] Idempotency keys for the record writer

Lab 3.4 · 25 min

Add idempotency keys to the catalogue's record-writing tool and show no duplicate after a crash.

[D3_4_idempotency_keys.ipynb](https://sdaiaacademy.github.io/ae-404/labs/D3_4_idempotency_keys.ipynb)

- [ ] Reproduce the duplicate after a crash (5 min)
- [ ] Add an idempotency table (7 min)
- [ ] Derive the key from the session and the step (4 min)
- [ ] Crash and retry fifty times, count the rows (5 min)
- [ ] Compensate a half-done action (4 min)
- [ ] ✱ Stretch: Show that the key still works after a harness upgrade renames the step

#### [day3#wrap-up] Three things to keep

*Day 3 · wrap-up*

- **Steer between steps.** Inboxes and a notification queue; subagents report what they were told; tools no wider than the orchestrator's.
- **Topology decides the reach of an error.** Isolation keeps a misread local; a pipeline passes it on unless a stage can check the source.
- **The log outlives the harness.** Resume from events, approvals as events, tools that are safe to retry.

#### [day3#next] Day 4: Measure the harness, then decide

*Next*

Finish any lab at home. Tomorrow every component built this week is removed in turn, and the numbers decide what stays.
