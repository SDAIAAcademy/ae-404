# Capstone brief · Nassakh for one long build task

The Digitisation Unit of Al-Warraq National Library (fictional) wants Nassakh to build catalogue services overnight,
unattended. The unit head will approve a harness only with measurements behind every component. Your capstone
is that harness and its evidence.

## The task

Choose **one** long build task from the case:

- `B1`, the twelve-function service of Days 1 and 2 (title keys, ISBN, catalogue years), or
- two of the mixed suite tasks `T09` to `T12` run as one session, or
- a new task of at least eight functions that you write from `catalogue_specs.py`, with hidden tests the agent never
  sees.

Whatever you choose, the hidden tests stay out of every prompt.

## What you build

1. **A role-separated harness** (planner, generator, evaluator) that exchanges work through files and stops on
   completion criteria written before work. Start from your Day 1 labs, from `nassakh.run_harness`, or from your own
   loop; a framework is allowed if you can explain every part of it.
2. **A memory layer** that writes, consolidates, retrieves and forgets, with a test that synthetic personal data
   planted in a past session is refused or expires on schedule.
3. **A durable session** with its event log apart from the harness, idempotent write tools and an approval pause
   before any irreversible action, with a test that kills the harness twice at random points (`durable.inject` is
   the model to follow).
4. **An ablation** of at least four variants (the full harness and at least three with one component removed) over at
   least three trials on the same tasks, the model held fixed. Report pass^k, acceptance with intervals over tasks,
   and tokens and minutes per accepted task.
5. **A design record**: keep, simplify or remove per component, with the number behind each call, and where the
   harness still needs human review.

## What you submit

A **public GitHub repository** whose README follows [`TEMPLATE_README.md`](TEMPLATE_README.md), with:

- the harness code and one command that reruns the ablation;
- the run directories (plan, hand-offs, verdicts, artefact, score), event logs and agent transcripts;
- the ablation results as CSV and the table in the README;
- the design record.

Use synthetic data only. Do not commit API keys: keep them in `.env`, which the repository ignores.

## Models and budget

Run the reported ablation on a hosted open-weight model, within the call budget your trainer gives you: plan the
matrix as in Lab 4.1, keep a margin for rate limits, and report which model, on which date and how many calls. Do not
mix models within one ablation. Develop and debug on the scripted stand-in first: it runs the whole matrix in seconds
and spends no calls, and the panel's live rerun uses it. Only when the cohort has no call budget does the trainer
accept an ablation run on the stand-in, and the README then says so in its first paragraph.

## The defence

Ten minutes of talk, then five of questions. In the questions the panel removes one component of your harness; you
predict the change in acceptance and cost, then rerun three tasks on the stand-in and explain what matched. The
reasoning is scored, not whether the prediction was right.

## Rubric

| Criterion | Weight | Full marks look like |
|---|---|---|
| Harness and hand-offs | 20 | Roles talk through files; criteria are written before work and checked in code; the run directory shows it |
| Memory and durability tests | 20 | The personal-data test and the two-kill test pass from a clean clone, with the event log as evidence |
| Ablation and statistics | 30 | Four or more variants, three or more trials, intervals over tasks, pass^k, cost and time per accepted task |
| Design record | 15 | A decision per component with its number; what is not measured is said; where people review is said |
| Reproducibility | 15 | A clean clone reruns the ablation with one command, gets the same table on the stand-in, and the hosted run's CSV, model name and date are in the repository |

## AI policy

AI-full: coding agents may write your code. Keep their transcripts in the repository. You defend the design live, so
you must be able to explain every component and every number.

## Follow-up task

After the course, repeat the ablation with a second hosted model (`HE_MODEL_B` in `labs/.env.example` is one), and
add a dated retest note to the design record: which component no longer pays, as in Lab 4.3.
