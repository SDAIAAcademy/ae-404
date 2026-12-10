---
course: "Harness Engineering for Long-Running and Multi-Agent Systems"
code: "AE-404"
version: "2027.1.0"
deck: "day1"
day: 1
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-404/slides/day1.html"
---

# Harness Engineering for Long-Running and Multi-Agent Systems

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
