# Answer key for trainers

What each lab plants, and the numbers the solution notebooks print with the scripted stand-in model and the
supplied seeds. All data is synthetic. With `HE_QUICK=1` some labs run fewer trials or seeds and print other numbers;
with a hosted model every number differs, and the shapes, not the values, are what to compare. Only Labs 1.1, 1.2,
1.3, 2.1, 4.1 and 4.3 call a model; with a hosted one their checks on the model's behaviour print an ℹ️ line and do
not stop the notebook.

## Day 1 · Long runs and role separation

| Lab | Planted | Expected (stand-in) |
|---|---|---|
| 1.1 Premature wrap-up | Profile A wraps up as its window fills and praises its own work | B1 (12 functions), three trials: stopped after 3, 10 and 5 functions; 1, 2 and 3 functions pass the hidden tests. Stand-in B passes 10, 7 and 11 |
| 1.2 Planner criteria | None: the criteria file and the stop rule are the fix | Passes 11, 9 and 12 of 12; 15 to 19 calls; 9,723 to 12,001 tokens; 51 to 62 minutes; 1 of 3 accepted; 29 checks, 6 functions without an edge check |
| 1.3 Lenient evaluator | Rubric line "a minor finding may still pass"; runs R1 to R5 | R1 T02, R2 T10, R3 T01, R4 T04, R5 T03. Excused findings in R1, R3, R5; R2 fails honestly; R4 is clean and wrong (`to_western_digits` fails the hidden tests). 6 of 6 excused findings are real bugs, all from edge checks |
| 1.4 Cost per accepted | 72 run logs, single loop against role separation | Accepted 21 of 36 against 6 of 36; tokens per run 3,441 against 3,236; per accepted task 5,899 against 19,414; minutes per accepted 41.2 against 78.6 |

## Day 2 · Context and memory

| Lab | Planted | Expected |
|---|---|---|
| 2.1 Compaction or reset | A 2,952-token log with ten DECISION lines | Compaction by A keeps 5 of 10 in 153 tokens and drops "years before 1300 AH are flagged"; the hand-off in code keeps 10 of 10 in 284 tokens; B's compaction keeps 8 of 10 in 227 |
| 2.2 Summaries | Sale catalogue AUC-1957 is forged | Orchestrator context 712, 1,399, 2,106, 2,631 tokens with transcripts; 70, 127, 181, 226 with summaries; 57 with file references. Dropping AUC-1957's lines fixes MS-13 |
| 2.3 Dated notes | Rule change (3 then 5 items), an expiring server note, a patron's mobile number, a booking with a name | 9 of 9 probes; the append-only store answers 3 items |
| 2.4 Two writers | Read-modify-write store; writers disagree on S6.tie_rule | 16 to 19 of 41 new facts lost (thread timing varies, and so does which writer's tie rule survives); 0 after per-writer logs and a merge; one conflict raised |

## Day 3 · Asynchronous, multi-agent and durable

| Lab | Planted | Expected |
|---|---|---|
| 3.1 Steering | AUC-1957 again, confirmed mid-run | Steering sent at about 62 to 125 simulated seconds, read at the next step of sub-MS-13; AUC-1957 skipped; 19 to 31 overlapping read pairs; wall time about 234 to 266 s against 763 to 823 s serial; all four chains correct |
| 3.2 Topologies | The collector's context fills; misreads grow with it | Five seeds: orchestrator-worker 8,040 tokens, 237 coordination, 4.6 minutes, 4.0 of 4 chains; pipeline 21,623, 4,652, 16.5, 2.8. Seed 0 misreads REG-1988 as 1998, REG-1930 as 1940, CON-1955 as 1965. The stretch re-read costs 1,991 tokens and fixes all four |
| 3.3 Resume | Fault injection, seed 7 | Kill-at at step 2, kill-after-write at step 3, approval, finish: 20 events; counts 6 records, 6 distinct, 6 in the public feed, 6 public |
| 3.4 Idempotency | Answer lost after commit | 2 rows plain, 1 keyed; uuid4 per attempt 2 rows, derived key 1; fifty rounds: 300 meant, 389 plain, 300 keyed; compensation leaves WRQ-2026-0004 withdrawn; renamed step 2 rows, accession key 1 |

## Day 4 · Measure the harness

| Lab | Planted | Expected |
|---|---|---|
| 4.1 Matrix | Budget 1,500 calls | Pilot calls per run: full 8.7, no-criteria 5.0, no-evaluator 6.3, no-memory 8.0, no-reset 9.3. Whole matrix 2,240 calls; choice 5 x 12 x 3 = 1,344; slice ratio 1.02 and 1.11, about 1,431; with a 20% margin, 5 x 10 x 3 = 1,120 |
| 4.2 Intervals | 300 runs on stand-in A | pass^1 / pass^3 / pass^5: full 0.62 / 0.19 / 0.00; pass@3 0.97. Removing criteria −0.47 (−0.52 to −0.42), evaluator −0.32 (−0.40 to −0.23), memory −0.18 (−0.28 to −0.08), reset −0.17 (−0.27 to −0.08): keep all four. Tokens per accepted task: full 7,191, no-criteria 26,924 |
| 4.3 Second model | B has a large window, seldom wraps up and gains little from the lesson notes | Removing the reset: A −0.12 (−0.18 to −0.05), B 0.00 (0.00 to 0.00); tokens per accepted on B 5,475 with, 6,462 without: simplify. Removing the memory notes: A −0.17 (−0.27 to −0.07), B −0.02 (−0.05 to 0.00); on B 5,475 with, 4,469 without: remove, the component that no longer pays. Stretch, the evaluator on B: −0.47 (−0.62 to −0.32), 5,475 with, 11,636 without: keep |
| 4.4 Design review | Claims 1 and 2 unsupported, 3 and 4 supported, 5 not measured | A 0.74, B 0.70, B without checker 0.34; B minus A −0.04 (−0.16 to +0.08); checker −0.36 (−0.48 to −0.22); coordination 35% of B's tokens; tokens per accepted batch 13,160 against 40,785. Recommendation: design A with B's checker as its evaluator |

## Where the numbers come from

`prepare_data.py` writes every supplied file with fixed seeds and checks that every planted bug behaves as described
(an edge bug passes the examples and fails an edge case; a visible bug fails an example). The reference results in
`data/reference/` are the solutions' outputs, used as safety nets in the participant notebooks.
