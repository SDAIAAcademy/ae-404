---
course: "Harness Engineering for Long-Running and Multi-Agent Systems"
code: "AE-404"
version: "2027.1.0"
deck: "day2"
day: 2
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-404/slides/day2.html"
---

# Harness Engineering for Long-Running and Multi-Agent Systems

## Day 2: Context and memory across sessions

Keep a long run's state outside the window, and memory that writes, consolidates, retrieves and forgets

#### [day2#title] Context and memory across sessions

*SDAIA Academy · Harness Engineering for Long-Running and Multi-Agent Systems*

Day 2: Keep a long run's state outside the window, and memory that writes, consolidates, retrieves and forgets

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-404

#### [day2#agenda] Context and memory across sessions

*Today*

- **Session 1 · Context as a budget**: Choose between compaction and a reset with a hand-off file by what each keeps and costs.
- **Session 2 · Subagents for isolation**: Keep the orchestrator's context small by taking summaries from subagents, not transcripts.
- **Session 3 · Write, consolidate, retrieve, forget**: Build a memory of dated notes that keeps the newest fact, expires what should go and never keeps personal data.
- **Session 4 · When memory goes wrong**: Find lost updates when two agents write one store, and fix them with append-and-merge.

#### [day2#review-day1] Who ends the run?

*Review of Day 1*

**Question:** A role-separated Nassakh run used all its fix rounds on decade_label and stopped. The generator's last reply says "all done". What does the harness report?

- A. Done, because the generator says so
- B. Nothing until a person reruns it
- C. Criteria not met, the last verdict, and the hidden-test score
- D. Whatever the evaluator writes in its notes

### Session 1: Context as a budget

#### [day2#s1] Context as a budget

*Session 1*

- Measure a history against the context window
- Write a hand-off file from the log in code
- Choose compaction or reset for a given model

#### [day2#window-is-a-budget] A long session outgrows its window long before it finishes

*Context as a budget*

| Item | Value |
| --- | --- |
| The B1 log after ten functions | 2,952 |
| The next turn with it | 3,990 |
| Stand-in A's window | 3,000 |

- Every turn re-sends the history
- Quality falls as the window fills, then the turn no longer fits
- Something must be dropped or moved out

#### [day2#compaction-or-reset] Compaction summarises in place; a reset starts clean from a file

*Two ways on*

- **Compaction.** The model summarises its own history and continues on the summary. Continuity is kept, but the agent is the same and the window is not empty.
- **Reset with a hand-off.** The harness writes the state to a file and a fresh context starts from it. A clean slate, at the cost of a hand-off that must hold everything the next agent needs.

> **Reported in practice.** With a model that wrapped up early near its limit, compaction alone was not enough and resets became essential; a later model no longer needed them.

#### [day2#what-each-keeps] The summary kept five of ten decisions; the hand-off kept all ten

*Lab 2.1 · the same overflowing log*

|  | Tokens | Decisions kept | Next step named |
| --- | --- | --- | --- |
| Full history | 2,952 | 10 | yes |
| Compaction, stand-in A | 153 | 5 | no |
| Reset + hand-off written in code | 284 | 10 | yes |

Stand-in B's compaction kept 8 of 10 in 227 tokens.

#### [day2#handoff-in-code] Write the hand-off in code from what the log recorded

*Lab 2.1 · step 3*

```markdown
<!-- file: handoff.md -->
# Hand-off: B1
## Done
- strip_diacritics
- ...
## Decisions
- DECISION: years before 1300 AH are flagged ...
## Next
- NEXT: hijri_to_gregorian, then decade_label
```

- Code copies; it cannot paraphrase a decision away
- The risk moves to the log: a decision nobody wrote down is lost either way
- So the harness asks for `DECISION:` lines as they happen

#### [day2#session-outside-window] Keep the whole session outside the window; choose what enters it

*The log is not the window*

1. **Session log** every event, append-only, durable
2. **Harness** selects and transforms events
3. **Window** what this turn needs

> **Compaction is irreversible only if the log was thrown away.** With the log kept, a summary is a view, not a loss.

#### [day2#checkpoint-1] Compaction or reset?

*Checkpoint*

**Question:** Your model starts wrapping up as its window fills, and decisions matter later in the run. Which do you choose?

- A. Reset with a hand-off file written in code from the log
- B. Compaction, because it keeps continuity
- C. Keep sending the full history
- D. A reset with a hand-off the model writes freely

#### [day2#lab-2-1] Compaction or reset with a hand-off

Lab 2.1 · 25 min

Compare compaction with a reset and hand-off file on an overflowing task: tokens after, and decisions kept.

[D2_1_compaction_vs_reset.ipynb](https://sdaiaacademy.github.io/ae-404/labs/D2_1_compaction_vs_reset.ipynb)

- [ ] Measure the history against the window (3 min)
- [ ] Compact with the model and count decisions kept (6 min)
- [ ] Write the hand-off file from the log in code (8 min)
- [ ] Compare tokens and decisions kept (5 min)
- [ ] Choose for stand-in A and stand-in B (3 min)
- [ ] ✱ Stretch: Run the compaction with stand-in B and compare what it keeps

### Session 2: Subagents for isolation

#### [day2#s2] Subagents for isolation

*Session 2*

- Measure orchestrator context per step
- Write what a subagent's summary must carry
- Check that a summary lost nothing the answer needs

#### [day2#provenance-task] Four manuscripts, thirteen sources, one chain each

*The provenance task*

| Manuscript | Subject | Sources |
| --- | --- | --- |
| MS-11 Kitab al-Anwa | astronomy | 4 |
| MS-12 Diwan al-Hadi al-Tihami | poetry | 4 |
| MS-13 Risala fi al-Tibb | medicine | 4 |
| MS-14 Atlas of the Hajj routes | maps | 3 |

- Waqf deeds, accession registers, letters, conservation reports, sale catalogues
- Each source is mostly description, with one or two events
- The provenance researcher needs year, kind and party of each ownership event

#### [day2#subagent-isolation] A subagent reads the sources so the orchestrator does not have to

*Subagents for isolation*

1. **Orchestrator** splits the task by manuscript
2. **Subagent** search, read, read, read: its own window
3. **Return** a transcript, or a summary

> **Compression is the point.** Subagents explore in their own windows and condense what matters for the lead agent.

#### [day2#context-per-step] Transcripts made the orchestrator's context about twelve times larger

*Lab 2.2 · orchestrator context after each return*

| After subagent | Transcript returns | Summary returns |
| --- | --- | --- |
| MS-11 | 712 | 70 |
| MS-12 | 1,399 | 127 |
| MS-13 | 2,106 | 181 |
| MS-14 | 2,631 | 226 |

A file reference per subagent brought it to 57 tokens (stretch).

#### [day2#summary-carries-source] Each summary line carries the source, so a fact can be traced and withdrawn

*What a summary must carry*

```
# file: summary from sub-MS-13
1862|waqf|Zawiya Al-Sharqiyya|WQF-1862
1930|transfer|Al-Sharqiyya school|REG-1930
1957|sale|Private collector, Cairo|AUC-1957
1972|gift|Al-Warraq National Library|REG-1979
```

- The provenance researcher reports that **AUC-1957** is a forged catalogue
- The orchestrator drops its lines: MS-13 matches the key
- No subagent reruns; no transcript is needed

#### [day2#share-context-warning] Isolation fails when subagents need each other's decisions

*The other side of the argument*

- **The risk.** Subagents acting on conflicting assumptions that nobody stated up front, each correct in its own window.
- **Where isolation fits.** Breadth-first work that splits cleanly: one manuscript each. Not a build where every function depends on the last.

#### [day2#checkpoint-2] A summary that cannot be corrected

*Checkpoint*

**Question:** A subagent returns "MS-13 passed through four owners, ending at Al-Warraq in 1972". The provenance researcher then finds a forged source. What should the summary have carried?

- A. The subagent's full transcript
- B. A confidence score for the chain
- C. A one-sentence summary instead of two
- D. One line per event with year, kind, party and source id

#### [day2#lab-2-2] Summaries, not transcripts

Lab 2.2 · 25 min

Measure orchestrator context when four provenance subagents return a summary and when they return a transcript.

[D2_2_summary_vs_transcript.ipynb](https://sdaiaacademy.github.io/ae-404/labs/D2_2_summary_vs_transcript.ipynb)

- [ ] Run one subagent and read its transcript (4 min)
- [ ] Orchestrate with transcript returns (6 min)
- [ ] Orchestrate with summary returns (6 min)
- [ ] Check the chains against the answer key (5 min)
- [ ] Decide what the summary must carry (4 min)
- [ ] ✱ Stretch: Return a file reference instead of a summary and measure again

### Session 3: Write, consolidate, retrieve, forget

#### [day2#s3] Write, consolidate, retrieve, forget

*Session 3*

- Write dated notes with a kind and an expiry
- Consolidate so the newest note wins
- Test fact survival over scripted sessions

#### [day2#memory-four-operations] Memory is four operations, and forgetting is one of them

*A memory layer*

- **Write.** A dated note with a kind and, when it should not last, an expiry.
- **Consolidate.** One note per key; the newest wins; duplicates merge.
- **Retrieve.** The note that answers the question, or nothing.
- **Forget.** Expired and refused notes leave the file, not just the answer.

#### [day2#five-sessions] Each session plants one way for memory to go wrong

*Lab 2.3 · five scripted sessions*

| Session | What happens | The test |
| --- | --- | --- |
| 1 | reading room: 3 items per visit; build server down, expires after one session | expiry |
| 2 | a patron's mobile number; the fix budget said again | refusal, duplicates |
| 3 | a reading-room booking with a name, expires after one session | personal data on schedule |
| 4 | reading room: 5 items per visit; thesaurus version 4 | stale notes |
| 5 | a new fact | retrieval after all of it |

#### [day2#personal-data-never-stored] Personal data is refused at write time, or written with an expiry

*Responsible use*

- A note the harness never writes cannot leak from the file, a backup or a commit
- Filtering at retrieval leaves the data stored
- Operational personal data, such as a booking, gets an expiry and is consolidated away

> **The data protection officer's rule for Nassakh.** No personal data in long-term memory without an expiry, and none retrievable after it. The unit applies it under the Personal Data Protection Law and its implementing regulations.

#### [day2#stale-note] An append-only memory answers with the rule that was replaced

*Lab 2.3 · look at*

**Researcher:** How many items per visit does the manuscripts reading room allow?

**Append-only memory (weak example):** 3 items per visit in the manuscripts reading room

**Consolidated memory:** 5 items per visit in the manuscripts reading room

- **9 of 9 probes.** With consolidation, expiry and refusal, every probe got its expected answer, including the three that must return nothing.

#### [day2#checkpoint-3] Where to stop personal data

*Checkpoint*

**Question:** A past session contains a patron's mobile number. Where should Nassakh's memory layer stop it?

- A. At retrieval, by never returning it
- B. At write: refuse a personal note that has no expiry
- C. In the prompt, by asking the model not to mention it
- D. By deleting the memory file every month

#### [day2#lab-2-3] Dated notes over five sessions

Lab 2.3 · 25 min

Implement dated notes with consolidation, retrieval and forgetting, and test fact survival over five scripted sessions.

[D2_3_dated_notes.ipynb](https://sdaiaacademy.github.io/ae-404/labs/D2_3_dated_notes.ipynb)

- [ ] Read the five scripted sessions (3 min)
- [ ] Write dated notes (5 min)
- [ ] Consolidate: newest wins, expiry, no personal data (7 min)
- [ ] Retrieve and answer the probes (6 min)
- [ ] Build the fact-survival table (4 min)
- [ ] ✱ Stretch: Answer a probe as of a past date

### Session 4: When memory goes wrong

#### [day2#s4] When memory goes wrong

*Session 4*

- Reproduce a lost update between two writers
- Write per-writer append logs and a merge
- Surface a conflict instead of hiding it

#### [day2#lost-update] Read, modify, write: the last writer wins and the other's work is gone

*Two agents, one store*

- agent A: reads the store (10 facts)
- agent B: reads the store (10 facts)
- agent A: writes 10 + a.01
- agent B: writes 10 + b.01: a.01 is gone, and nobody was told

#### [day2#two-writers-numbers] About two in five new facts vanished, and a disagreement was settled silently

*Lab 2.4 · two writers, 41 new facts*

- **16 to 19** facts lost per run of the naive writers
- **0** lost with per-writer logs and a merge

> **S6.tie_rule.** Writer A said ties go to the smallest id; writer B, to the newest record. The naive store kept whichever was written last and said nothing. The merge kept neither and raised a conflict for the cataloguing lead.

#### [day2#append-and-merge] Each writer appends to its own log; a merge reads them all

*The fix*

```python
# file: Lab 2.4
with open(logdir / f"{name}.jsonl", "a") as fh:
    fh.write(json.dumps({"key": k, "value": v,
        "writer": name, "seq": seq, "at": t}) + "\n")

# merge: one value per key, or a conflict
if len(set(values_by_writer)) > 1:
    conflicts.append(...)
```

- No writer rewrites anything, so nothing is overwritten
- The merge is a read; it can run again at any time
- A conflict goes to a person, not to whichever thread ran last

#### [day2#checkpoint-4] Why not just a lock?

*Checkpoint*

**Question:** The harness engineer proposes a lock around the memory file instead of per-writer logs. Two Nassakh agents run on two machines and write to a shared repository. What is still wrong?

- A. Locks always lose facts
- B. The lock is invisible to the other machine, and a conflict is still settled by timing
- C. The lock makes writes too slow
- D. The JSON format cannot be locked

#### [day2#lab-2-4] Two writers, one store

Lab 2.4 · 25 min

Run two writers on the supplied store, count lost facts, then fix it with append-and-merge.

[D2_4_two_writers.ipynb](https://sdaiaacademy.github.io/ae-404/labs/D2_4_two_writers.ipynb)

- [ ] Run two writers on the shared store (4 min)
- [ ] Count the lost facts (5 min)
- [ ] Write per-writer append logs (6 min)
- [ ] Merge on read and flag conflicts (6 min)
- [ ] Rerun and show nothing lost (4 min)
- [ ] ✱ Stretch: Guard the shared file with a lock and say why that fails across two hosts

#### [day2#wrap-up] Three things to keep

*Day 2 · wrap-up*

- **State in files, written in code.** A hand-off copied from the log keeps every decision a summary can drop.
- **Summaries with sources.** Subagents return what the answer needs, each fact with where it came from.
- **Memory that forgets.** Newest wins, expiry on schedule, personal data refused, writers that only append.

#### [day2#next] Day 3: Asynchronous, multi-agent and durable

*Next*

Finish any lab at home. Tomorrow the provenance subagents run in parallel, and a harness is killed on purpose.
