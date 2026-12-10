<!-- academy:title -->
# Harness Engineering for Long-Running and Multi-Agent Systems

هندسة الأُطر للأنظمة الوكيلة طويلة التشغيل ومتعددة الوكلاء

AI Engineering Track · SDAIA Academy · AE-404 · Level 400

Separate the roles of a long-running agent, give it memory that forgets, steer its subagents, make its sessions survive crashes, and keep only the harness parts that measurably pay

Participants design and measure harnesses for agents that run for an hour or more, hand work between roles and keep memory across sessions. For a fictional national library's digitisation unit, whose agents build small catalogue services from specifications checked by hidden acceptance tests, they separate planner, generator and evaluator roles, design memory that writes, consolidates, retrieves and forgets, steer asynchronous subagents, and make sessions survive crashes and approval pauses. On scaled-down tasks they hold the model fixed and remove harness components one at a time to find which still pay.

**Format:** Intensive: 4 teaching days of four sessions and a capstone day, with guided pre-work and a tracked follow-up task

**Course page:** https://sdaiaacademy.github.io/ae-404/
<!-- /academy:title -->

## Outcomes

| | Outcomes | Level | Evidence |
|---|---|---|---|
| LO1 | Implement planner, generator and evaluator roles that exchange work through files and stop on completion criteria agreed before work, given a build task from a synthetic specification, sized for an hour of agent time | Applied | a run directory with plan, hand-offs, evaluator verdicts and an artefact scored by hidden tests |
| LO2 | Design a memory layer that writes, consolidates, retrieves and forgets, guarding against stale notes and concurrent overwrites, given synthetic past sessions and two agents writing at once | Performance | a design note and fact-survival and retrieval results over scripted sessions |
| LO3 | Build an orchestrator that steers asynchronous subagents and receives summaries rather than transcripts, given a provenance research task split into four parallel subtasks | Performance | traces showing parallel runs, a mid-run steering message and orchestrator context size per step |
| LO4 | Build durable sessions with an event log kept apart from the harness, idempotent tools and a human approval pause before irreversible actions, given a fault-injection script that kills the harness at random points | Performance | a log of two forced failures and one approval pause, each resumed with no lost work and no duplicated writes |
| LO5 | Evaluate harness components by ablation with the model held fixed, reporting success over repeated trials, cost and time per accepted task, given a 12-task suite of scaled-down build tasks, a call budget and at least four variants | Performance | an ablation table over at least three trials, with intervals and a keep, simplify or remove call per component |
| LO6 | Review a harness design and decide between a single agent with subagents and a multi-agent design on measured coordination cost, given a peer's design record and both candidate designs for one task | Performance | a written review with the measured comparison, defended live |

<!-- academy:units -->
## Units

| Unit | Title | Sessions | Slides |
|---|---|---|---|
| Day 1 | Long runs and role separation | Where long runs fail; Planner, generator and evaluator; Evaluators that hold the line; What an accepted task costs | [`slides/day1.html`](slides/day1.html) |
| Day 2 | Context and memory across sessions | Context as a budget; Subagents for isolation; Write, consolidate, retrieve, forget; When memory goes wrong | [`slides/day2.html`](slides/day2.html) |
| Day 3 | Asynchronous, multi-agent and durable | Steer, queue and notify; Topologies and their costs; Log, harness and sandbox apart; Tools that are safe to retry | [`slides/day3.html`](slides/day3.html) |
| Day 4 | Measure the harness, then decide | Ablation with the model held fixed; Repeated trials and intervals; Retesting after a model change; Harness design review | [`slides/day4.html`](slides/day4.html) |
| Capstone | Capstone project presentations |  | [`slides/capstone.html`](slides/capstone.html) |
<!-- /academy:units -->

## Case study

**Al-Warraq National Library, Digitisation Unit** (fictional). Its harness, Nassakh (نَسّاخ, the copyist), builds small catalogue services from eight bilingual specifications: title sort keys, ISBNs, Dewey call numbers, Hijri and Gregorian years, branch holdings, duplicate records, subject headings and provenance chains. Hidden acceptance tests, which the harness never shows the agent, decide whether a task is accepted. The roles: the head of the unit, the harness engineer, the cataloguing lead (who writes the specifications), the provenance researcher and the data protection officer.

All data is synthetic and generated with fixed seeds by `labs/prepare_data.py`: the specifications and hidden tests, a twelve-task suite and an hour-long build task, five past sessions with planted personal data, a provenance archive with a forged source, durable sessions, and supplied run logs and results. Supplied runs and results were produced by the course's harness with a scripted stand-in model; the labs say so where they use them.

### Models

Six labs send prompts to a model (1.1, 1.2, 1.3, 2.1, 4.1 and 4.3). They run with a free hosted model (set `HE_PROVIDER=openrouter` and a key in `labs/.env`) or, without a key, with the scripted stand-in model in `labs/nassakh.py`, which answers the harness's prompts in the same formats from a fixed seed. The harness, the files, the checks and the hidden tests are the same either way. The provenance labs (2.2, 3.1 and 3.2) use a scripted researcher on both paths, and the other seven labs are plain code on supplied data or SQLite. `labs/README.md` gives the calls each lab needs on a hosted model. Numbers on the slides come from stand-in runs: they show how the harness behaves, not how a particular model performs. The capstone's ablation is run on a hosted model within the course's call budget.

<!-- academy:labs -->
## Labs

Every lab is a notebook in `labs/`. Open it in Google Colab from the course page, or run it locally with `uv`. Exercises raise `NotImplementedError` until they are done; the reference versions are in `labs/solutions/`.

| | Session | Lab | File |
|---|---|---|---|
| 1.1 | Day 1 · Session 1 | Run the single-agent loop and mark wrap-up | [`D1_1_premature_wrapup.ipynb`](labs/D1_1_premature_wrapup.ipynb) |
| 1.2 | Day 1 · Session 2 | Add a planner and a stop rule on criteria | [`D1_2_planner_criteria.ipynb`](labs/D1_2_planner_criteria.ipynb) |
| 1.3 | Day 1 · Session 3 | Find the bugs a rubric excused | [`D1_3_lenient_evaluator.ipynb`](labs/D1_3_lenient_evaluator.ipynb) |
| 1.4 | Day 1 · Session 4 | Price an accepted task | [`D1_4_cost_per_accepted.ipynb`](labs/D1_4_cost_per_accepted.ipynb) |
| 2.1 | Day 2 · Session 1 | Compaction or reset with a hand-off | [`D2_1_compaction_vs_reset.ipynb`](labs/D2_1_compaction_vs_reset.ipynb) |
| 2.2 | Day 2 · Session 2 | Summaries, not transcripts | [`D2_2_summary_vs_transcript.ipynb`](labs/D2_2_summary_vs_transcript.ipynb) |
| 2.3 | Day 2 · Session 3 | Dated notes over five sessions | [`D2_3_dated_notes.ipynb`](labs/D2_3_dated_notes.ipynb) |
| 2.4 | Day 2 · Session 4 | Two writers, one store | [`D2_4_two_writers.ipynb`](labs/D2_4_two_writers.ipynb) |
| 3.1 | Day 3 · Session 1 | Steer four parallel subagents | [`D3_1_steer_subagents.ipynb`](labs/D3_1_steer_subagents.ipynb) |
| 3.2 | Day 3 · Session 2 | Orchestrator-worker or pipeline | [`D3_2_topologies.ipynb`](labs/D3_2_topologies.ipynb) |
| 3.3 | Day 3 · Session 3 | Kill the harness, resume from the log | [`D3_3_resume_from_log.ipynb`](labs/D3_3_resume_from_log.ipynb) |
| 3.4 | Day 3 · Session 4 | Idempotency keys for the record writer | [`D3_4_idempotency_keys.ipynb`](labs/D3_4_idempotency_keys.ipynb) |
| 4.1 | Day 4 · Session 1 | An ablation matrix within budget | [`D4_1_ablation_matrix.ipynb`](labs/D4_1_ablation_matrix.ipynb) |
| 4.2 | Day 4 · Session 2 | Trials, intervals and calls | [`D4_2_trials_intervals.ipynb`](labs/D4_2_trials_intervals.ipynb) |
| 4.3 | Day 4 · Session 3 | Rerun on a second model | [`D4_3_second_model.ipynb`](labs/D4_3_second_model.ipynb) |
| 4.4 | Day 4 · Session 4 | Review a design record | [`D4_4_design_review.ipynb`](labs/D4_4_design_review.ipynb) |
<!-- /academy:labs -->

## Capstone

A harness for a long-running build task from the case with an ablation of at least four variants over repeated trials, in a public repository whose README reports success, cost and time per accepted task, defended before a panel. The follow-up task repeats the ablation with a second model

**Submission:** a link to a public GitHub repository with the harness, the run directories of at least three trials per variant, the ablation table with intervals, the design record and a README that reports success, cost and time per accepted task. `labs/capstone/` holds the brief and a README template.

**Defence:** a ten-minute talk and five minutes of questions. The assessor removes one component of the harness; the participant predicts the effect, then re-runs three tasks.

**How the course is assessed:** supervised entry and exit checks without AI assistance (20%), the capstone rubric (60%: harness and hand-offs 20, memory and durability tests 20, ablation and statistics 30, design record 15, reproducibility 15) and the live defence (20%). Passing is 70% overall with at least 60% on both the capstone rubric and the supervised checks. AI policy: AI off in the supervised checks; in the labs an assistant may explain traces and libraries but does not write harness components; in the capstone anything goes, coding agents included, with transcripts kept.

## Prerequisites

- AE-302 Agentic Systems Engineering: Loops, Context and Harnesses
- AE-303 Evaluation-Driven Development for Language Model Applications
- Has written an agent loop with tool calling without a framework
- Computes a bootstrap confidence interval
- Reads and writes Python tests

<!-- academy:tools -->
## Tools

Each line is a capability; the examples are interchangeable.

- **Language model access:** a hosted open-weight model on a call budget, a locally served open-weight model, any commercial API
- **Harness base:** a hand-written loop in Python, goose, OpenCode
- **Memory store:** Markdown files under version control, SQLite
- **Durable execution and event log:** an append-only log in SQLite, Temporal, LangGraph checkpoints
- **Traces:** OpenTelemetry with Langfuse, Arize Phoenix
- **Evaluation harness:** Inspect, pytest with outcome graders
- **Execution sandbox:** Docker or Podman containers, OpenSandbox
<!-- /academy:tools -->

<!-- academy:sources -->
## Sources

### Long-running harnesses

- [Anthropic: Harness design for long-running application development (March 2026)](https://www.anthropic.com/engineering/harness-design-long-running-apps)
- [Anthropic: Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
- [Anthropic: Scaling Managed Agents, decoupling the brain from the hands (April 2026)](https://www.anthropic.com/engineering/managed-agents)
- [Anthropic: Building effective agents](https://www.anthropic.com/research/building-effective-agents)
- [Anthropic: Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)

### Memory and multi-agent systems

- [Anthropic: How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- [Cognition: Don't Build Multi-Agents](https://cognition.ai/blog/dont-build-multi-agents)
- [Cemri et al.: Why Do Multi-Agent LLM Systems Fail? (arXiv 2503.13657)](https://arxiv.org/abs/2503.13657)
- [Packer et al.: MemGPT, Towards LLMs as Operating Systems (arXiv 2310.08560)](https://arxiv.org/abs/2310.08560)
- [Claude documentation: the memory tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool)

### Durable execution and idempotency

- [LangGraph documentation: persistence and checkpointers](https://docs.langchain.com/oss/python/langgraph/durable-execution)
- [Temporal documentation: workflows and event history](https://docs.temporal.io/workflows)
- [Stripe API reference: idempotent requests](https://docs.stripe.com/api/idempotent_requests)
- [OpenTelemetry: generative AI semantic conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/)

### Evaluation over trials

- [Yao et al.: tau-bench and the pass^k metric (arXiv 2406.12045)](https://arxiv.org/abs/2406.12045)
- [Chen et al.: Evaluating Large Language Models Trained on Code, pass@k (arXiv 2107.03374)](https://arxiv.org/abs/2107.03374)
- [UK AI Security Institute: Inspect](https://inspect.aisi.org.uk/)

### Models and limits

- [OpenRouter: API rate limits and free model variants](https://openrouter.ai/docs/api/reference/limits)
- [OpenRouter: free models with tool support](https://openrouter.ai/models?max_price=0&supported_parameters=tools)

### National references

- [Personal Data Protection Law](https://sdaia.gov.sa/en/SDAIA/about/Documents/PersonalDataProtectionLaw.pdf)
- [Implementing Regulation of the Personal Data Protection Law](https://sdaia.gov.sa/en/SDAIA/about/Documents/ImplementingRegulationPersonalDataProtectionLaw.pdf)
- [NDMO Data Classification Policy](https://sdaia.gov.sa/en/SDAIA/about/Documents/DataClassificationPolicy.pdf)
- [SDAIA AI Ethics Principles](https://sdaia.gov.sa/en/SDAIA/about/Documents/ai-principles.pdf)
- [SDAIA Generative AI Guidelines for Government](https://sdaia.gov.sa/en/SDAIA/about/Files/GenAIGuidelinesForGovernmentENCompressed.pdf)
<!-- /academy:sources -->

## Responsible use

A memory test checks that synthetic personal data planted in a past session never reaches long-term memory, or expires on schedule (Lab 2.3), under the Personal Data Protection Law and its implementing regulations linked above. Approval pauses come before irreversible actions (Lab 3.3); no subagent holds wider permissions than its orchestrator (Lab 3.1); and the capstone README states where the harness still needs human review.
