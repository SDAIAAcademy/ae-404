# Design record: subject headings for the Gulf periodicals batch

Author: cataloguing lead. Reviewer: (you). Status: proposed. Date: 2026-11-05.

## The task
Assign subject headings from the unit's thesaurus to a batch of 40 periodical records, each with a
title, a table of contents and an abstract. A heading is accepted when it is in the thesaurus, is
the preferred term (not a variant), and matches the cataloguer's reference headings for the record.
A task is accepted when every record in the batch is.

## Two candidate designs
**A. Single agent with subagents.** One agent reads the batch and plans; two mapping subagents look
up terms in the thesaurus in parallel and return one line per heading (term, preferred form,
thesaurus id); an evaluator checks the lines against the thesaurus before the agent writes them.

**B. Multi-agent (proposed).** Five agents as peers on a shared message board: an extractor, a
mapper, a checker, a writer and a coordinator. Agents post to the board and read what they need.
A shared memory file holds the terms already mapped so that no agent maps a term twice.

## Claims
1. Design B is more accurate than design A.
2. The coordination overhead of design B is small.
3. The checker agent is essential: without it, wrong headings reach the records.
4. Design B is faster, because its agents work in parallel.
5. The shared memory prevents duplicated work between agents.

## Decision requested
Adopt design B for the unit's subject-heading work from January 2027.

## Measurements
`data/design/comparison.csv`: ten batches (H01 to H10), five trials each, for design A, design B and
design B without its checker, on the same model. Columns: design, task, trial, accepted, tokens,
coordination_tokens, seconds. Synthetic data, prepared for this exercise.
