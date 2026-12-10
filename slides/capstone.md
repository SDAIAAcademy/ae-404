---
course: "Harness Engineering for Long-Running and Multi-Agent Systems"
code: "AE-404"
version: "2027.1.0"
deck: "capstone"
day: 5
language: "en"
view: "trainee"
source: "https://sdaiaacademy.github.io/ae-404/slides/capstone.html"
---

# Harness Engineering for Long-Running and Multi-Agent Systems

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
