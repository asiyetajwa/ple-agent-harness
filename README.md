# PLE Agent Harness

An open-source autonomous agent harness for Google's Kaggle competition
"Agent Harness on Physical-Engineering's Last Exam": long-horizon professional
engineering tasks across structural, civil, electrical and mechanical
engineering, solved end to end and independently checked before anything
counts as done.

## The idea

Engineering runs on independent checking: a second engineer, who did not do
the work, verifies it against the brief and the codes before it is signed.
This harness rebuilds that institution for agent-produced work.

1. **Constraint Ledger**: the brief and its files are compiled into a formal
   list of checkable requirements, each tagged hard or scored, with the
   brief's own gates, counts and questions copied in word for word and
   superseded revisions set aside. A second pass opens every project file
   the first one never accounted for.
2. **Solver**: an agent produces the deliverable against the ledger, and can
   look at drawings and scanned pages as pictures.
3. **Independent check calculation**: a fresh agent that is never shown the
   deliverable works out the deciding values, answers and findings from the
   project documents, as a checking engineer's independent calculation.
4. **Independent Sign-Off**: another fresh agent, never shown the solver's
   reasoning, verifies every requirement, executing the check wherever one
   can be executed, and compares the deliverable with the independent
   calculation. A pass counts only with an excerpt from output it produced.
5. **Constraint-directed repair**: failures return with their evidence; only
   the failing part is redone, the project's inputs are never changed, and
   every hard executable requirement is re-checked after each repair.
6. **Budget Governor**: time per phase from the task's limit, tokens per
   phase, and a stop when a repair round no longer reduces the failures.

The competition gives an entry one model, so every phase runs on the declared
model: independence comes from isolation (no phase sees another's reasoning)
and from execution, not from a second model.

## Status

Build in progress. The full build specification is in [SPEC.md](SPEC.md).

## Licence

MIT
