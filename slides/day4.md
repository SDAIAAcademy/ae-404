---
course: "Harness Engineering for Long-Running and Multi-Agent Systems"
code: "AE-404"
version: "2027.1.0"
deck: "day4"
day: 4
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-404/slides/day4.html"
---

# Harness Engineering for Long-Running and Multi-Agent Systems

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
