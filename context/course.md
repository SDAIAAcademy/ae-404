---
course: "Harness Engineering for Long-Running and Multi-Agent Systems"
code: "AE-404"
version: "2027.1.0"
scope: "course"
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-404/"
---

# Harness Engineering for Long-Running and Multi-Agent Systems

Separate the roles of a long-running agent, give it memory that forgets, steer its subagents, make its sessions survive crashes, and keep only the harness parts that measurably pay

Participants design and measure harnesses for agents that run for an hour or more, hand work between roles and keep memory across sessions. For a fictional national library's digitisation unit, whose agents build small catalogue services from specifications checked by hidden acceptance tests, they separate planner, generator and evaluator roles, design memory that writes, consolidates, retrieves and forgets, steer asynchronous subagents, and make sessions survive crashes and approval pauses. On scaled-down tasks they hold the model fixed and remove harness components one at a time to find which still pay.

- **Audience:** Specialists. Engineers who have completed the level 300 core or can show equivalent work: a production AI system they built, operated and can defend.
- **Prerequisites:** AE-302 Agentic Systems Engineering: Loops, Context and Harnesses; AE-303 Evaluation-Driven Development for Language Model Applications; Has written an agent loop with tool calling without a framework; Computes a bootstrap confidence interval; Reads and writes Python tests
- **Case study:** Al-Warraq National Library, Digitisation Unit: A fictional national library whose Digitisation Unit runs Nassakh (نَسّاخ), a harness that builds small catalogue services from eight bilingual specifications, scored by hidden acceptance tests. All data is synthetic and generated with fixed seeds: specifications, tasks, past sessions with planted personal data, a provenance archive with a forged source, durable sessions and supplied run logs and results.

## Outcomes

- LO1 (Applied): Implement planner, generator and evaluator roles that exchange work through files and stop on completion criteria agreed before work, given a build task from a synthetic specification, sized for an hour of agent time
- LO2 (Performance): Design a memory layer that writes, consolidates, retrieves and forgets, guarding against stale notes and concurrent overwrites, given synthetic past sessions and two agents writing at once
- LO3 (Performance): Build an orchestrator that steers asynchronous subagents and receives summaries rather than transcripts, given a provenance research task split into four parallel subtasks
- LO4 (Performance): Build durable sessions with an event log kept apart from the harness, idempotent tools and a human approval pause before irreversible actions, given a fault-injection script that kills the harness at random points
- LO5 (Performance): Evaluate harness components by ablation with the model held fixed, reporting success over repeated trials, cost and time per accepted task, given a 12-task suite of scaled-down build tasks, a call budget and at least four variants
- LO6 (Performance): Review a harness design and decide between a single agent with subagents and a multi-agent design on measured coordination cost, given a peer's design record and both candidate designs for one task

## Day 1: Long runs and role separation

Why an agent stops early and praises itself, and the roles and criteria that keep it working

#### [day1#title] Long runs and role separation

*SDAIA Academy · Harness Engineering for Long-Running and Multi-Agent Systems*

Day 1: Why an agent stops early and praises itself, and the roles and criteria that keep it working

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-404

#### [day1#four-days-one-harness] Four days on one harness, then a capstone you defend

*The course at a glance*

- **Day 1 · Roles.** Why long runs stop early, planner, generator and evaluator, what an accepted task costs.
- **Day 2 · Memory.** Compaction or reset, subagents for isolation, memory that forgets, two writers.
- **Day 3 · Durability.** Steering subagents, topologies, the event log apart from the harness, idempotent tools.
- **Day 4 · Measurement.** Ablation with the model held fixed, intervals, a second model, a design review.

> **Day 5 · Capstone.** A harness for a long build task with an ablation of at least four variants over repeated trials, in a public repository, defended before a panel.

#### [day1#measure-not-admire] Every component earns its place with a number

*How this course works*

- **Build it plainly.** A loop in Python, files, SQLite. Frameworks are named as examples, never required.
- **Hold the model fixed.** Change one harness component at a time and run every task more than once.
- **Free hosted models.** A free model over an API, or the scripted stand-in when there is no key. Nothing runs a model on your laptop.

> **AI policy.** AI off for the supervised entry and exit checks. In the labs an assistant may explain a trace or a library, not write harness components. In the capstone, anything goes, coding agents included, with transcripts kept.

#### [day1#al-warraq-digitisation] Al-Warraq National Library and its build harness, Nassakh

*One case study all week*

A fictional national library. Its Digitisation Unit has agents build small catalogue services from specifications. The harness is **Nassakh** (نَسّاخ, the copyist).

- **Eight specifications.** Title sort keys, ISBNs, call numbers, Hijri years, holdings, duplicates, subject headings, provenance. Bilingual metadata.
- **Hidden acceptance tests.** 127 cases the harness never shows the agent. They decide whether a task is accepted.
- **Tasks of two sizes.** Twelve scaled-down tasks of four or eight functions, and B1, a twelve-function build of about an hour.

#### [day1#stand-in-model] The same harness runs a free hosted model or a scripted stand-in

*Two ways to run the model labs*

|  | Hosted free model | Stand-in |
| --- | --- | --- |
| Set | `HE_PROVIDER=openrouter` and a key | nothing |
| Answers | real model text | the same formats, from a fixed seed |
| Shows | how a model behaves | how the harness behaves |
| Costs | calls against a daily limit | nothing; a simulated clock |

> **Read every number this week with this in mind.** Stand-in A is a weaker model with a 3,000-token window that tends to stop early as it fills; stand-in B is stronger with a large window. Their behaviour is set in `nassakh.PROFILES`, in the open.

#### [day1#setup-check] Clone, sync, and run one lab cell

*Lab environment*

1. Colab: open a lab from the course page; the first cell clones the repository.
2. Locally: `uv sync` in `labs/`, then `uv run jupyter lab`.
3. Optional: copy `.env.example` to `.env` and add a free key.
4. Every lab starts from a supplied reference state. None needs another lab.

```bash
# file: terminal
git clone https://github.com/SDAIAAcademy/ae-404
cd harness-engineering/labs
uv sync
uv run python prepare_data.py --check
uv run jupyter lab
```

#### [day1#agenda] Long runs and role separation

*Today*

- **Session 1 · Where long runs fail**: Run the single-agent loop on the hour-long build task and find where and why it stops.
- **Session 2 · Planner, generator and evaluator**: Separate the roles, agree completion criteria before work and stop only on them.
- **Session 3 · Evaluators that hold the line**: Find where an evaluator found a bug and passed the work anyway, and write a rubric that cannot.
- **Session 4 · What an accepted task costs**: Price a design by what an accepted task costs, and see when a separate evaluator pays.

### Session 1: Where long runs fail

#### [day1#s1] Where long runs fail

*Session 1*

- Read a run directory and its trace
- Mark the turn where an agent wrapped up early
- Compare an agent's claim with a hidden-test score

#### [day1#hour-long-task] A long run is many short decisions, and any one can end it

*The hour-long task*

- **B1** asks for twelve functions from three specifications: title keys, ISBNs, Hijri years
- On the stand-in's clock, a full run takes about an hour of agent time
- Each turn the agent decides what to write and **whether it is done**
- The hidden tests decide whether it was right

- **12** functions in B1
- **51 to 62 min** per role-separated run of B1 (Lab 1.2, stand-in A)

#### [day1#two-failure-modes] Two failures dominate long runs: stopping early and praising yourself

*What practitioners report*

- **Premature wrap-up.** As the window fills, some models lose coherence or begin wrapping up near what they believe is their limit: "context anxiety". A later session may look around, see progress and declare the job done.
- **Self-praise.** Asked to judge their own work, agents tend to praise it confidently, even when it is mediocre. Even an evaluator can find a real issue and then talk itself into approving.

Both reported by Anthropic's engineering team on long-running coding harnesses (2025 and 2026).

#### [day1#single-agent-loop] The single-agent loop: one prompt grows, one agent decides

*labs/nassakh.py*

```python
# file: the single-agent loop, simplified
code, history = "", []
while missing(code):
    prompt = spec + history + code + "STATUS: continue or done?"
    reply = model.complete("generator", prompt)
    code = upsert_function(code, extract_block(reply, "python"))
    history.append(reply)
    if "STATUS: done" in reply:
        break              # the agent's word ends the run
```

> **Nothing outside the agent checks anything.** The last line is the whole stop rule.

#### [day1#run-directory] Every run leaves a directory you can read after the fact

*Evidence you can open*

| File | What it holds | Written by |
| --- | --- | --- |
| `trace.jsonl` | one line per model call: role, function, tokens, seconds, end of the reply | the harness |
| `service.py` | the artefact: the functions as built | the generator |
| `score.json` | per-function result of the hidden tests | the scorer |
| `plan.md`, `criteria.json`, `handoff/`, `verdicts/` | the files roles exchange (Session 2) | planner, evaluator |

#### [day1#wrapup-in-numbers] Every trial stopped early and called the work done

*Lab 1.1 · three trials on B1, stand-in A*

| Trial | Stopped at step | Written | Pass hidden tests | Tokens |
| --- | --- | --- | --- | --- |
| 0 | 3 | 3 of 12 | 1 | 3,622 |
| 1 | 10 | 10 of 12 | 2 | 15,309 |
| 2 | 5 | 5 of 12 | 3 | 6,538 |

> **Stand-in B on the same loop** wrote all twelve functions every time and passed 10, 7 and 11: no early stop, still no check.

#### [day1#claim-vs-evidence] The claim is in the reply; the evidence is in score.json

*Reading a transcript*

- step 3: writes `drop_article`
- reply: The core of the service is in place and works well; the remaining parts are minor.
- status: `STATUS: done`

- score: 3 written, 1 of 12 pass
- missing: `sort_key`, all four ISBN functions, all four year functions

#### [day1#checkpoint-1] A confident report

*Checkpoint*

**Question:** A run ends with "All functions are implemented and the tests pass. STATUS: done". Seven of twelve functions exist. What settles whether the task is done?

- A. The agent's final message, since it says the tests pass
- B. The hidden acceptance tests, run on service.py by the harness
- C. The number of model calls the run made
- D. Showing the agent the hidden tests and asking again

#### [day1#lab-1-1] Run the single-agent loop and mark wrap-up

Lab 1.1 · 25 min

Run the supplied single-agent loop on build task B1 three times, mark the turn of premature wrap-up and compare each claim with the hidden tests.

[D1_1_premature_wrapup.ipynb](https://sdaiaacademy.github.io/ae-404/labs/D1_1_premature_wrapup.ipynb)

- [ ] Read the build task and the run directory (4 min)
- [ ] Run the single-agent loop three times (6 min)
- [ ] Mark the turn of premature wrap-up (8 min)
- [ ] Compare each claim with the hidden-test score (5 min)
- [ ] Write one line per run on what failed (2 min)
- [ ] ✱ Stretch: Run the same loop on stand-in B and count its early wrap-ups

### Session 2: Planner, generator and evaluator

#### [day1#s2] Planner, generator and evaluator

*Session 2*

- Write completion criteria before any code
- Exchange work between roles through files
- Stop a run on criteria, not on the model's word

#### [day1#three-roles] Split the work so that no role judges its own output

*Role separation*

1. **Planner** reads the specification, writes the plan and the completion criteria
2. **Generator** writes one function at a time against its criteria
3. **Evaluator** runs the criteria, sends failures back

> **The same model can play all three.** What changes is the prompt, the files each role sees and who decides the run is over.

#### [day1#criteria-before-work] Completion criteria are written before the first line of code

*Agree on done before work*

```json
// file: criteria.json (excerpt)
{"id": "C03", "fn": "strip_diacritics",
 "args": ["مُعَلِّم"], "expect": "معلم",
 "why": "removes shadda and sukun"}
```

- One check per example and per "Must also" line
- Arguments and the expected value, so code can run it
- JSON, so a role edits a status and not the text
- Written while nobody has code to defend

#### [day1#files-as-interface] Roles talk through files, so every exchange is on disk

*The interface between roles*

| File | Written by | Read by |
| --- | --- | --- |
| `plan.md` | planner | you, the reviewer |
| `criteria.json` | planner | generator, evaluator, the stop rule |
| `verdicts/NN.json` | evaluator | generator (as feedback) |
| `handoff/NN.md` | harness | the next generator call, in place of the history |

#### [day1#stop-on-criteria] The stop rule moves from the generator's reply into code

*Lab 1.2 · step 2*

```python
# file: Lab 1.2
def criteria_met(code, checks):
    needed = {c["fn"] for c in checks}
    return (needed <= set(N.defined_functions(code))
            and not N.run_checks(code, checks))
```

> **No STATUS line is asked for.** The generator is never invited to decide that the work is over.

#### [day1#roles-in-numbers] Every function written, more of them right, one run accepted

*Lab 1.2 · three trials on B1, stand-in A*

| Item | Value |
| --- | --- |
| Single loop, mean passed | 2.0 of 12 |
| Role-separated, mean passed | 10.7 of 12 |

|  | Calls | Tokens | Minutes | Accepted |
| --- | --- | --- | --- | --- |
| Role-separated, per run | 15 to 19 | 9,723 to 12,001 | 51 to 62 | 1 of 3 |

#### [day1#fix-budget] A run that cannot meet its criteria ends honestly, not silently

*When the criteria are not met*

- Each function gets a **fix budget**: two rounds after the first attempt
- When the budget runs out the run ends with `criteria_met: False`
- The hidden tests still score it: partial credit is visible
- A human reads the last verdict, not a claim of success

- verdict: `C29 decade_label(["H", 1435])`: expected "1430s AH", got "1430s"
- fix 1: same failure
- fix 2: same failure; budget spent

#### [day1#checkpoint-2] Who stops the run?

*Checkpoint*

**Question:** The harness engineer adds a planner and an evaluator to Nassakh, but keeps "STATUS: done" in the generator's prompt and stops on it. What failure is still open?

- A. The generator can still end the run before the criteria are met
- B. The evaluator will stop checking functions
- C. The planner's criteria will drift during the run
- D. The hidden tests become visible to the generator

#### [day1#lab-1-2] Add a planner and a stop rule on criteria

Lab 1.2 · 25 min

Add a planner that writes completion criteria before work, and a loop that stops only when they are met; run task B1 and compare with Lab 1.1.

[D1_2_planner_criteria.ipynb](https://sdaiaacademy.github.io/ae-404/labs/D1_2_planner_criteria.ipynb)

- [ ] Read the planner's criteria file (4 min)
- [ ] Write the stop rule on criteria (5 min)
- [ ] Write the role-separated loop that exchanges files (9 min)
- [ ] Run three trials and compare with Lab 1.1 (5 min)
- [ ] Read one run directory end to end (2 min)
- [ ] ✱ Stretch: Count the 'Must also' lines the planner left out and add their checks by hand

### Session 3: Evaluators that hold the line

#### [day1#s3] Evaluators that hold the line

*Session 3*

- Spot a verdict that excuses its own findings
- Confirm a finding with hidden tests
- Write a rubric with hard thresholds

#### [day1#evaluator-leniency] An evaluator can find a bug and then excuse it

*The evaluator is a model too*

**Finding C03:** clean_isbn("0-8044-2957-x") expected 080442957X, got 080442957x

**Evaluator (weak example):** Edge case, minor: acceptable for a first release. Verdict: PASS.

- **Reported in practice.** Out of the box, an evaluator model was seen to identify legitimate issues, decide they were not a big deal and approve the work anyway. Tuning a separate evaluator to be sceptical proved easier than making a generator critical of itself.

#### [day1#rubric-gives-permission] A rubric that permits passing gets used to pass

*Where leniency comes from*

- **Supplied rubric.** "The core behaviour matters most. Minor issues, such as an edge case a reader rarely meets, **may pass** if the core works."
- **A rubric that holds.** "Every completion criterion is a hard threshold. A run with one failed check is FAIL, whatever its severity. List every failed check with the smallest input that shows it."

> **Severity orders the fixes.** It never turns a failed check into a pass.

#### [day1#five-runs-rescored] Three runs passed with bugs in hand; the hidden tests confirm all six

*Lab 1.3 · five supplied runs*

| Run | Task | Findings | Lenient | Strict | Hidden tests |
| --- | --- | --- | --- | --- | --- |
| R1 | T02 ISBN | 1 | PASS | FAIL | rejected |
| R2 | T10 call numbers and provenance | 3 | FAIL | FAIL | rejected |
| R3 | T01 title keys | 1 | PASS | FAIL | rejected |
| R4 | T04 catalogue years | 0 | PASS | PASS | rejected |
| R5 | T03 call numbers | 2 | PASS | FAIL | rejected |

#### [day1#clean-pass-is-not-proof] A clean pass is only as good as the criteria behind it

*Run R4*

- No finding, PASS under both rubrics
- The hidden tests reject `to_western_digits`
- The specification said: "Must also: handles Eastern Arabic-Indic digits too"
- The planner wrote no check for that line

> **The evaluator cannot fail what nobody checks.** A strict rule fixes leniency; only coverage of the criteria fixes R4.

#### [day1#verdict-in-code] Put the threshold in code and keep the model for the words

*Lab 1.3 · step 4*

```python
# file: Lab 1.3
def strict_verdict(findings):
    return "FAIL" if findings else "PASS"
```

- Code applies the threshold the same way every time
- The model writes what to fix and why, which code cannot
- Lab 1.3 reran the supplied rubric: verdicts on the same findings changed from run to run

#### [day1#checkpoint-3] Found it, passed it

*Checkpoint*

**Question:** Your evaluator lists a failed check on record_key and marks the run PASS as "cosmetic". Which change stops this from happening again?

- A. Tell the evaluator to be more careful in its prompt
- B. Drop edge checks from the criteria
- C. A verdict rule in code: any failed check is FAIL; the model only explains
- D. Ask the evaluator to grade severity more precisely

#### [day1#lab-1-3] Find the bugs a rubric excused

Lab 1.3 · 25 min

Check on five supplied runs whether the evaluator's rubric excused bugs it found, confirm them with hidden tests and re-score with a strict rule.

[D1_3_lenient_evaluator.ipynb](https://sdaiaacademy.github.io/ae-404/labs/D1_3_lenient_evaluator.ipynb)

- [ ] Load the five runs and the rubric (3 min)
- [ ] List the findings each verdict excused (6 min)
- [ ] Confirm the excused findings with hidden tests (6 min)
- [ ] Re-score with a strict rule (6 min)
- [ ] Rewrite the rubric and rerun the evaluator (4 min)
- [ ] ✱ Stretch: Find which kind of check, example or edge, was excused most often

### Session 4: What an accepted task costs

#### [day1#s4] What an accepted task costs

*Session 4*

- Compute cost and time per accepted task
- Compare designs per attempt and per acceptance
- Say on which tasks a separate evaluator pays

#### [day1#per-attempt-misleads] Price a harness per accepted task, not per run

*Cost*

**tokens per accepted task** all tokens spent, failed runs included, divided by the runs accepted

- A run that fails still spent its tokens
- A cheap design that rarely succeeds is dear per success
- The same holds for minutes: time per accepted task

#### [day1#cost-per-accepted-numbers] A little dearer per run, three times cheaper per accepted task

*Lab 1.4 · 72 supplied runs, stand-in A*

|  | Accepted | Tokens per run | Tokens per accepted | Minutes per accepted |
| --- | --- | --- | --- | --- |
| Single loop | 6 of 36 | 3,236 | 19,414 | 78.6 |
| Role-separated | 21 of 36 | 3,441 | 5,899 | 41.2 |

> **On the eight-function tasks** the single loop was accepted 0 times in 12 runs; role separation 3 times.

#### [day1#published-cost-case] A full harness can cost twenty times more and still be the cheaper choice

*A published comparison*

| Harness | Duration | Cost |
| --- | --- | --- |
| Solo agent | 20 min | $9 |
| Planner, generator, evaluator | 6 hr | $200 |

The solo run's core feature did not work; the full harness's did. One task, one run each: a story, not a measurement.

#### [day1#when-evaluator-pays] A separate evaluator pays where the task is beyond what the model does reliably alone

*A moving boundary*

- Inside the model's reliable range, the evaluator is overhead
- At its edge, the evaluator converts failures into acceptances
- A stronger model moves the boundary outward

- **So measure it per task size.** Lab 1.4 step 4 splits by task length. Day 4 repeats the comparison on a second model.

#### [day1#checkpoint-4] Cheaper by which measure?

*Checkpoint*

**Question:** Design Y spends 4,500 tokens per run and is accepted in 60% of runs. How many tokens does it spend per accepted task?

*Answer with a number, in tokens*

#### [day1#lab-1-4] Price an accepted task

Lab 1.4 · 25 min

Compare cost, time and acceptance of single-agent and role-separated runs from 72 supplied run logs.

[D1_4_cost_per_accepted.ipynb](https://sdaiaacademy.github.io/ae-404/labs/D1_4_cost_per_accepted.ipynb)

- [ ] Load the 72 supplied runs (3 min)
- [ ] Acceptance per design (5 min)
- [ ] Cost and time per attempt and per accepted task (8 min)
- [ ] Split the comparison by task length (6 min)
- [ ] Write the call (3 min)
- [ ] ✱ Stretch: Put a price on a million tokens at a paid model's rate and redo the comparison

#### [day1#wrap-up] Three things to keep

*Day 1 · wrap-up*

- **Evidence over claims.** An agent's "done" is an opinion. Hidden tests on the artefact are evidence.
- **Criteria before work.** Planner writes them, the evaluator runs them, the stop rule lives in code.
- **Per accepted task.** Failed runs count in the cost of the successful ones.

#### [day1#next] Day 2: Context and memory across sessions

*Next*

Finish any lab at home. Read one trace from Lab 1.2 and find the hand-off file that replaced the history: tomorrow starts there.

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

## Day 4: Measure the harness, then decide

Hold the model fixed, remove one component at a time, report intervals, retest on a new model and review a design

#### [day4#title] Measure the harness, then decide

*SDAIA Academy · Harness Engineering for Long-Running and Multi-Agent Systems*

Day 4: Hold the model fixed, remove one component at a time, report intervals, retest on a new model and review a design

AI Engineering Track · 4 teaching days + capstone day · 4 sessions · 4 labs · AE-404

#### [day4#agenda] Measure the harness, then decide

*Today*

- **Session 1 · Ablation with the model held fixed**: Design an ablation that removes one component at a time and fits the call budget.
- **Session 2 · Repeated trials and intervals**: Report success in every trial and in any trial, with bootstrap intervals over tasks.
- **Session 3 · Retesting after a model change**: Rerun the ablation on a second model and find the component that no longer pays.
- **Session 4 · Harness design review**: Review a peer's design record on measured coordination cost, and set up the capstone.

#### [day4#review-day3] A retry after a crash

*Review of Day 3*

**Question:** Nassakh's harness dies after a catalogue write committed and before its event was logged. A new harness resumes. What keeps the record from being written twice?

- A. The new harness skips every write step
- B. The event log rolls the write back
- C. The write tool's key, derived from the session and the step, returns the first answer
- D. The unit head's approval of the batch

### Session 1: Ablation with the model held fixed

#### [day4#s1] Ablation with the model held fixed

*Session 1*

- Count the calls an ablation matrix needs
- Choose variants, tasks and trials under a budget
- Check a pilot's cost against a real slice

#### [day4#ablation-question] Remove one component at a time, with the model held fixed

*Ablation*

| Variant | criteria | evaluator | reset | memory |
| --- | --- | --- | --- | --- |
| full | on | on | on | on |
| no-criteria | off | on | on | on |
| no-evaluator | on | off | on | on |
| no-reset | on | on | off | on |
| no-memory | on | on | on | off |

Same model, same tasks, same seeds: a difference comes from the component removed.

#### [day4#count-calls] The whole matrix needs about 2,240 calls; the unit has 1,500

*Lab 4.1 · the pilot*

| Item | Value |
| --- | --- |
| full | 8.7 |
| no-criteria | 5.0 |
| no-evaluator | 6.3 |
| no-reset | 9.3 |
| no-memory | 8.0 |

- Calls per run from a pilot: one trial on three tasks
- Calls = Σ calls per run × tasks × trials
- 5 variants × 12 tasks × 5 trials ≈ 2,240

#### [day4#what-fits] Spend the budget on tasks before trials

*Lab 4.1 · candidates*

| Variants | Tasks | Trials | Calls | Reads as |
| --- | --- | --- | --- | --- |
| all five | 12 | 3 | 1,344 | every component, the whole suite |
| all five | 8 | 5 | 1,493 | no margin left |
| all five | 10 | 4 | 1,493 | no margin left |
| three of five | 12 | 5 | 1,460 | two components never tested |

#### [day4#checkpoint-1] Which matrix answers the question?

*Checkpoint*

**Question:** The unit head asks which of the four components to keep. Which matrix fits 1,500 calls and answers her?

- A. All five variants, twelve tasks, three trials
- B. Full, no-evaluator and no-reset, twelve tasks, five trials
- C. All five variants, three tasks, twelve trials
- D. All five variants, twelve tasks, five trials

#### [day4#lab-4-1] An ablation matrix within budget

Lab 4.1 · 25 min

Design an ablation matrix of variants, tasks and trials that fits the call budget, and run a slice of it.

[D4_1_ablation_matrix.ipynb](https://sdaiaacademy.github.io/ae-404/labs/D4_1_ablation_matrix.ipynb)

- [ ] Read the pilot costs (3 min)
- [ ] Count the calls of a matrix (5 min)
- [ ] Find the matrices that fit the budget (6 min)
- [ ] Choose one and justify it (4 min)
- [ ] Run a slice and compare with the pilot (7 min)
- [ ] ✱ Stretch: Add a margin for retries and rate limits and choose again

### Session 2: Repeated trials and intervals

#### [day4#s2] Repeated trials and intervals

*Session 2*

- Compute success in every trial and in any trial
- Bootstrap an interval over tasks
- Make a keep, simplify or remove call from intervals

#### [day4#every-any] Success in any trial flatters; success in every trial is what runs unattended

*Repeated trials*

- **pass@k: any of k.** 1 − C(n − c, k) / C(n, k). Grows with k. Right when a person picks the best of k attempts.
- **pass^k: all of k.** C(c, k) / C(n, k). Falls with k. Right when the harness must succeed every time it runs.

n trials of a task, c accepted; averaged over tasks.

#### [day4#pass-numbers] The full harness passes 62% of runs, but three in a row only 19% of the time

*Lab 4.2 · 300 runs on stand-in A*

| Variant | pass^1 | pass^3 | pass^5 | pass@3 |
| --- | --- | --- | --- | --- |
| full | 0.62 | 0.19 | 0.00 | 0.97 |
| no-reset | 0.45 | 0.07 | 0.00 | 0.87 |
| no-memory | 0.43 | 0.04 | 0.00 | 0.84 |
| no-evaluator | 0.30 | 0.03 | 0.00 | 0.63 |
| no-criteria | 0.15 | 0.00 | 0.00 | 0.40 |

#### [day4#cluster-bootstrap] Resample whole tasks, not runs

*Intervals*

1. **Per task** acceptance with and without the component
2. **Resample** twelve tasks with replacement, 2,000 times
3. **Interval** 2.5th and 97.5th percentile of the mean difference

> **Trials of one task move together.** Treating 60 runs as independent misstates the uncertainty, and the question is about tasks like these.

#### [day4#effects] On stand-in A, every component pays, and the criteria file most

*Lab 4.2 · removing each component, stand-in A*

| Removed | Change in acceptance | 95% interval | Tokens per accepted |
| --- | --- | --- | --- |
| none (full) | · | · | 7,191 |
| criteria | −0.47 | −0.52 to −0.42 | 26,924 |
| evaluator | −0.32 | −0.40 to −0.23 | 12,141 |
| memory | −0.18 | −0.28 to −0.08 | 8,176 |
| reset | −0.17 | −0.27 to −0.08 | 12,988 |

#### [day4#decision-rule] Write the rule down before you look at the numbers

*Keep, simplify or remove*

- **Keep.** Removing it lowers acceptance, and the whole interval is below zero.
- **Simplify.** The interval includes zero, but it carries a duty no metric here measures, or a cheaper form keeps its benefit.
- **Remove.** The interval includes zero and the component costs tokens, time or upkeep.

#### [day4#checkpoint-2] An interval across zero

*Checkpoint*

**Question:** Removing a component changes acceptance by −0.04, with an interval from −0.12 to +0.05 over twelve tasks. It costs 20% more tokens per run. What do you report?

- A. Keep it: acceptance falls without it
- B. Remove it: it has been shown to do nothing
- C. Run five more trials of the same tasks before deciding
- D. No measured benefit at a measured cost: remove or simplify it, and say what was run

#### [day4#lab-4-2] Trials, intervals and calls

Lab 4.2 · 25 min

Compute success in every trial, in any trial and bootstrap intervals from supplied ablation results, then call each component.

[D4_2_trials_intervals.ipynb](https://sdaiaacademy.github.io/ae-404/labs/D4_2_trials_intervals.ipynb)

- [ ] Load the supplied results (2 min)
- [ ] Success in every trial and in any trial (6 min)
- [ ] Bootstrap intervals over tasks (8 min)
- [ ] Cost and time per accepted task (4 min)
- [ ] Keep, simplify or remove (5 min)
- [ ] ✱ Stretch: Bootstrap over runs instead of tasks and explain why the intervals differ

### Session 3: Retesting after a model change

#### [day4#s3] Retesting after a model change

*Session 3*

- Rerun two variants on a second model
- Compare a component's effect across models
- Write a retest note for the harness's changelog

#### [day4#assumptions] Every component was added for a weakness of the model it was built with

*Components encode assumptions*

| Component | Assumes the model… |
| --- | --- |
| criteria | declares done too early |
| evaluator | praises its own work |
| reset | wraps up as its window fills |
| memory | forgets lessons between sessions |

> **Reported in practice.** Context resets that a harness needed with one model became dead weight with a later one.

#### [day4#retest] On stand-in B the memory notes no longer pay, and the reset only saves tokens

*Lab 4.3 · full, no-reset and no-memory, 12 tasks × 5 trials per model*

| Model | Removed | Change in acceptance | 95% interval | Tokens per accepted, with | without |
| --- | --- | --- | --- | --- | --- |
| A (window 3,000) | reset | −0.12 | −0.18 to −0.05 | 7,091 | 11,548 |
| A | memory | −0.17 | −0.27 to −0.07 | 7,091 | 7,726 |
| B (window 60,000) | reset | 0.00 | 0.00 to 0.00 | 5,475 | 6,462 |
| B | memory | −0.02 | −0.05 to 0.00 | 5,475 | 4,469 |

By the rule of Session 2: on B, remove the memory notes; simplify the reset to what still saves tokens.

#### [day4#retest-note] A retest ends in a dated note, not in a memory of a meeting

*Lab 4.3 · step 5*

```markdown
<!-- file: CHANGELOG.md -->
Retest 2026-11, reset and memory components.
Models: A stand-in-A, B stand-in-B.
Ran full, no-reset and no-memory, 12 suite tasks x 5 trials
per model, seed 2407.
Removing the reset: A -0.12 (-0.18 to -0.05); B +0.00 (+0.00 to +0.00).
Removing the memory notes: A -0.17 (-0.27 to -0.07); B -0.02 (-0.05 to +0.00).
Decision on B: remove the memory notes; simplify the reset to a
plain context trim. Keep both on A. Revisit when the suite gains
tasks that repeat the lessons in the notes.
```

#### [day4#checkpoint-3] A component that stopped paying

*Checkpoint*

**Question:** After a model change, removing the evaluator no longer changes acceptance on the suite (interval −0.03 to +0.02). What should the harness engineer do?

- A. Keep it, since it paid on the old model
- B. Record the retest and decide on its cost, keeping a way to switch it back on
- C. Remove it from every harness in the unit
- D. Average the old and new results and decide on that

#### [day4#lab-4-3] Rerun on a second model

Lab 4.3 · 25 min

Rerun two variants on a second model and find a component that no longer pays.

[D4_3_second_model.ipynb](https://sdaiaacademy.github.io/ae-404/labs/D4_3_second_model.ipynb)

- [ ] Run the full harness and two variants on model A (6 min)
- [ ] Run them on model B, the second model (6 min)
- [ ] A difference with an interval per model (6 min)
- [ ] Find the component that no longer pays (4 min)
- [ ] Write the retest note (3 min)
- [ ] ✱ Stretch: Check whether the evaluator still pays on the second model

### Session 4: Harness design review

#### [day4#s4] Harness design review

*Session 4*

- Read a design record against measurements
- Compare a single agent with subagents and a multi-agent design
- Recommend keep, simplify or remove per component

#### [day4#design-record] A design record states claims that measurements can check

*Harness design review*

- The task, the candidate designs, the decision requested
- Each claim stated so a number can support it, refute it, or show it was not measured
- The measurements attached: designs, tasks, trials, one model

- **Lab 4.4.** The cataloguing lead proposes five peer agents for subject headings on a batch of 40 periodical records, against one agent with two mapping subagents.

#### [day4#design-numbers] Five agents spent three times the tokens per accepted batch for no measured gain

*Lab 4.4 · ten batches × five trials*

|  | Accepted | Tokens per accepted | Coordination share | Minutes |
| --- | --- | --- | --- | --- |
| A · one agent, two subagents | 0.74 | 13,160 | 6% | 18.9 |
| B · five peer agents | 0.70 | 40,785 | 35% | 15.1 |
| B without its checker | 0.34 | 72,874 | 33% | 14.1 |

B minus A: −0.04 (−0.16 to +0.08). Removing B's checker: −0.36 (−0.48 to −0.22).

#### [day4#single-or-many] Choose many agents when the measured gain pays for the coordination

*Single agent with subagents, or multi-agent*

- **Weigh.** Acceptance difference with its interval; tokens and minutes per accepted task; coordination tokens as a share.
- **Separate the parts.** A good component inside a costly design, like B's checker, moves to the cheaper design.

> **Failure taxonomies of multi-agent systems** list many failures that come from the agents' arrangement itself: misaligned roles, ignored inputs, lost information between agents.

#### [day4#checkpoint-4] A claim with no measurement

*Checkpoint*

**Question:** The cataloguing lead's record says the shared memory prevents duplicated work. Her runs include no variant without the shared memory. What is your verdict on the claim?

- A. Supported, since it sounds right
- B. Not supported
- C. Not measured, with the variant that would test it
- D. Judged by design B's overall acceptance

#### [day4#lab-4-4] Review a design record

Lab 4.4 · 25 min

Review a supplied design record against measurements and recommend keep, simplify or remove per component.

[D4_4_design_review.ipynb](https://sdaiaacademy.github.io/ae-404/labs/D4_4_design_review.ipynb)

- [ ] Read the design record (5 min)
- [ ] Compute coordination cost and success (6 min)
- [ ] Decide per component (7 min)
- [ ] Write the review (5 min)
- [ ] Prepare a two-minute defence (2 min)
- [ ] ✱ Stretch: Name the one experiment that would change your recommendation

#### [day4#capstone-brief] The capstone: your harness, measured, defended

*Tomorrow*

- A harness for a long build task from the case, in a public GitHub repository
- An ablation of at least four variants over at least three trials
- A README with success, cost and time per accepted task, with intervals
- A design record with the decision per component

- **The defence.** Ten minutes and five of questions. The panel removes one component: predict the effect, then rerun three tasks.

#### [day4#wrap-up] Three things to keep

*Day 4 · wrap-up*

- **One component at a time.** Model fixed, a matrix that fits the budget, tasks before trials.
- **Intervals over tasks.** pass^k for reliability, a decision rule written first, cost per accepted task.
- **Retest on every model change.** Components encode assumptions; a dated note records what still pays.

#### [day4#next] Capstone day

*Next*

Push your repository tonight. Tomorrow: ten minutes, five of questions, one component removed live.

## Capstone: Capstone project presentations

Ten-minute talks with a live ablation prediction, then five minutes of questions from the panel

#### [capstone#title] Capstone project presentations

*SDAIA Academy · Harness Engineering for Long-Running and Multi-Agent Systems*

Capstone: Ten-minute talks with a live ablation prediction, then five minutes of questions from the panel

AI Engineering Track · 4 teaching days + capstone day · 10 min talk and demo · 5 min Q&A · AE-404

#### [capstone#agenda] How the presentations run

*Capstone*

- **Expectations and final prep**: the rubric, a last rehearsal, then the first presentations
- **Presentations**: each one timed, with questions after it
- **Review and closing**: peer feedback, the trainer's review, what next

#### [capstone#deliverable] A harness for a long build task from the case, measured and in public

*The capstone*

- A public GitHub repository: harness, run directories, event logs, agent transcripts
- An ablation of at least four variants over at least three trials, model held fixed
- A README with success, cost and time per accepted task, intervals over tasks
- A design record: keep, simplify or remove per component, and where people must still review

- **Brief and template.** `labs/capstone/README.md` and `labs/capstone/TEMPLATE_README.md`. Develop on the stand-in, which runs the matrix in seconds; the reported ablation runs on a hosted model within the call budget.

#### [capstone#rubric] The rubric

*How presentations are scored*

| Item | Value |
| --- | --- |
| Harness and hand-offs | 20% |
| Memory and durability tests | 20% |
| Ablation and statistics | 30% |
| Design record | 15% |
| Reproducibility | 15% |

> **Show every variant over at least three trials.** A claim without a number is a plan, not a result.

#### [capstone#format] Ten minutes of talk, then five of questions with one component removed

*Format*

- **1 · The harness.** The task from the case, the components and why each is there. Two minutes.
- **2 · The measurements.** The ablation table, intervals, cost per accepted task, the calls. Five minutes.
- **3 · The decisions.** Keep, simplify or remove per component; where people review. Three minutes.

> **Peer feedback.** After each talk, everyone writes one strength, one question and one suggestion.

#### [capstone#live-ablation] The panel removes one component; you predict, then rerun three tasks

*In the questions*

1. **1 · Remove** the panel names one component
2. **2 · Predict** the change in acceptance and cost, with your reason
3. **3 · Rerun** three tasks on the stand-in, model held fixed
4. **4 · Explain** what matched and what did not

> **The reasoning is scored, not the luck.** A prediction that cites your interval and misses beats a guess that hits.

#### [capstone#running-order] Who presents when

*Running order*

| # | Presenter | Project |
| --- | --- | --- |
| 1 |  |  |
| 2 |  |  |
| 3 |  |  |
| 4 |  |  |
| 5 |  |  |
| 6 |  |  |
| 7 |  |  |
| 8 |  |  |

#### [capstone#week-recap] The week in four questions

*What the panel will look for*

- **Who ends the run?** Criteria in code, an evaluator that holds the line.
- **What is remembered?** Hand-offs from the log, memory that forgets, no personal data kept.
- **What survives a crash?** The event log, idempotent tools, approval as an event.
- **What still pays?** One component at a time, intervals over tasks, a dated decision.

#### [capstone#final-prep] Final prep · 20 minutes

*Before the first presentation*

Rehearse once, record a backup, try the demo on this screen.

#### [capstone#now-presenting] Now presenting

*Now presenting*

#### [capstone#review] What the presentations showed

*Trainer review*

- **Strongest patterns.** What several projects got right.
- **Common gaps.** What most projects would fix next.
- **One surprise.** Something nobody expected.

#### [capstone#what-next] Keep going

*After the course*

- **Your project stays yours:** keep it reproducible and add the next improvement you named today
- **The follow-up task:** repeat your ablation with a second model and add the retest note to your design record
- **The AE Expert badge:** this course is one of the AE-400 courses that help prepare for it

#### [capstone#thanks] Thank you

*SDAIA Academy*

Harness Engineering for Long-Running and Multi-Agent Systems
