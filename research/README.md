# Research direction index

THE ANTI-DEMO tracks execution-failure questions through scoped experiments. Publication requires executable code, a declared fault model, recorded effects, reproducible evidence, and explicit limits.

| Direction | Status | Current evidence or proposed question |
| --- | --- | --- |
| Duplicate Execution | PUBLISHED — Episode 001 only | A lost post-commit receipt followed by retry causes a second posting |
| Revoked Authority | PLANNED | How should execution respond when a grant changes before effect commitment? |
| Crash Recovery | PLANNED | What persisted evidence supports a decision after a process restart? |
| Concurrent Execution | PLANNED | Which endpoint and caller guarantees are required when workers race? |
| Evidence Drift | PLANNED | When does a prior observation cease to support a current decision? |
| Unknown Outcome | PUBLISHED — Episode 001 only | An exact match in an intact local ledger resolves this receipt-loss case |
| Broken Handoff | PLANNED | Which task, authority, and responsibility bindings must survive a participant handoff? |

Episode 001 is the sole published executable experiment. Its two classifications describe the same experiment and evidence set.

All experiments beyond Episode 001 are PLANNED. Broader cases in the two published directions, including unavailable ledgers and incomplete observations, are also PLANNED. This index contains no implementation or scheduling commitment.

## Entry requirements for future experiments

- State the operation, intended authorization, initial state, and observer assumptions.
- Define a controlled fault and the expected invariants before comparing policies.
- Isolate execution state and preserve raw effects as well as caller state.
- Publish an executable reproduction path and meaningful rejection controls.
- State which conclusions depend on endpoint guarantees or trustworthy observation.

Proposals require separate approval before implementation. The public repository scope covers reference experiments and evidence review.
