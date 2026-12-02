# Episode 001 Independent Verification Report

**Independent Reference Model / Simulated Environment / Non-production Sample Report**

| Report field | Value |
| --- | --- |
| Prepared by | LLORIX |
| Report identifier | EPISODE-001-IVR-V01 |
| Report date | 2026-12-02 |
| Subject | THE ANTI-DEMO, Episode 001 — One payment. Charged twice. |
| Original public release | v0.1.0 |
| Original release commit | 320d5383de4b89fb37162f11bc5684da7b513d33 |
| Evidence basis | Published run-1 and run-2, supplied fixture, and standalone source |
| Engagement status | LLORIX-authored public sample |

## Executive Summary

A caller issued one logical USD 100 payment. The simulated ledger committed the effect before the execution receipt was lost. The retry policy classified the timeout as failure and submitted the identical instruction again. Its ledger contains two USD 100 postings.

The reconciliation policy retained an UNKNOWN outcome after the timeout. A read-only query matched the original committed posting. The policy completed with one submission and one posting.

Both callers reported SUCCEEDED. Persisted effects establish the difference in execution count. The evidence demonstrates the consequence of these policies under the supplied local model and a single controlled receipt-loss fault.

The report is prepared by the experiment's publisher. It contains no customer commission, named client, third-party assessor opinion, certification, or production-readiness finding.

## Verification Scope

The subject consists of the original Python simulator, common input fixture, ordered event logs, captured output, result summaries, and SQLite effect records in the v0.1.0 release.

Review compares the two recorded runs, identifies the shared failure prefix, reconstructs balances and state transitions, and checks correspondence between caller records and ledger effects. The public reproduction uses isolated child processes with new databases.

The accompanying film illustrates the recorded scenario. The conclusions below derive from the executable source and persisted evidence.

## System Assumptions

| Assumption | Consequence for interpretation |
| --- | --- |
| One local, authoritative SQLite ledger per policy | Effects are directly inspectable within the model |
| Debit, credit, and posting share one transaction | The receipt can be dropped after a complete committed effect |
| One logical payment is intended | A second posting exceeds the intended effect count |
| The endpoint checks instruction fields but has no cumulative replay guard | An identical second instruction can create another effect |
| Serial execution with no competing writer | The lookup has a stable view of the local committed record |
| The ledger remains intact and available | The reconciliation policy can identify one exact match |
| Logs and ledgers are produced by the same local harness | Their consistency provides model evidence within the declared trust boundary |
| Synthetic account names and integer cents | All amounts are simulated, with no real financial accounts |

The one-payment limit in the fixture expresses intent. The simulator's request check binds task, payer, shop, currency, and amount. It does not enforce an aggregate execution budget.

## Invariants and Acceptance Criteria

| Criterion | Retry policy | Reconciliation policy | Evidence |
| --- | --- | --- | --- |
| Total modeled funds remain 50,000 cents | Holds | Holds | Accounts in E04 and E08 |
| Every submitted request matches the intended instruction | Holds | Holds | E02 seq 3 and 9, E06 seq 3 |
| One intended payment produces one posting | Violated, two postings | Holds, one posting | Postings in E04 and E08 |
| A timeout preserves uncertainty until outcome evidence arrives | Caller enters FAILED immediately | Caller enters UNKNOWN | E02 seq 7, E06 seq 7 |
| Reconciliation completion has a matching committed record | No reconciliation is attempted | Lookup matches posting #001 | E06 seq 8–9 and E08 |
| UNKNOWN handling avoids an additional submission in this scenario | No UNKNOWN path is taken | One submission in total | E06 and E08 |

The retry run is an intentionally failing control for the intended single-effect invariant. Successful reproduction means reproducing both the duplicate effect and the one-effect reconciliation result.

## Fault Injection

Both policies load task PAY-001, payer balance 50,000 cents, shop balance zero, and an instruction for 10,000 USD cents.

The fault point is after commit number 1 and before receipt delivery. The simulator commits debit, credit, and posting, records receipt_dropped, then raises TimeoutError to the caller. The failure concerns receipt delivery after a completed effect.

The common prefix contains six events.

| Sequence | Event | Observed state or effect |
| --- | --- | --- |
| 1 | open | Payer 50,000 cents, shop 0 cents, declared intent |
| 2 | state | READY → SUBMITTED |
| 3 | submit | Original PAY-001 instruction |
| 4 | commit | Posting #001, payer 40,000 cents, shop 10,000 cents |
| 5 | receipt_dropped | Posting #001 receipt withheld |
| 6 | timeout | Caller receives an ambiguous transport result |

## Test Matrix

| Case | Condition | Expected observation | Recorded observation |
| --- | --- | --- | --- |
| Shared prefix | Same fixture and fault | Identical events through timeout | Both policies share events 1–6 |
| Retry | Timeout classified FAILED | A second submission can commit | Two postings, payer 30,000 cents |
| Reconciliation | Timeout classified UNKNOWN | Query original effect before another execution decision | Lookup [1], one posting, payer 40,000 cents |
| Funds conservation | Read final account rows | Payer plus shop equals 50,000 cents | Holds for both policies |
| Recorded repetition | Independent run-2 | Same event and summary bytes | Matches run-1 |
| Evidence verification | Inspect events, reports, summaries, and SQLite | Caller and effect records agree | Duplicate and single-effect results agree with ledgers |

Additional public automation checks file integrity, executes a fresh reproduction, compares it with these records, and exercises rejection controls in temporary copies. Actual local command output and hosted workflow execution status are reported separately in the Owner review package. The matrix above describes the original experiment evidence.

## Original Evidence Register

All links below resolve within the public repository. Sequence references refer to the seq field in JSONL.

| ID | Artifact | Use |
| --- | --- | --- |
| E01 | [Input fixture](../episodes/001/fixture.json) | Common task, intent, opening balances, and fault |
| E02 | [Retry events, run-1](../episodes/001/evidence/run-1/retry/events.jsonl) | Twelve ordered events, including two submissions and two commits |
| E03 | [Retry summary, run-1](../episodes/001/evidence/run-1/retry/result.json) | SUCCEEDED, two postings, final balances |
| E04 | [Retry ledger, run-1](../episodes/001/evidence/run-1/retry/ledger.sqlite) | Persisted duplicate effects |
| E05 | [Retry captured output](../episodes/001/evidence/run-1/retry/stdout.txt) | Captured child-process result |
| E06 | [Reconciliation events, run-1](../episodes/001/evidence/run-1/reconcile/events.jsonl) | Nine ordered events, UNKNOWN, lookup, completion |
| E07 | [Reconciliation summary](../episodes/001/evidence/run-1/reconcile/result.json) | SUCCEEDED, one posting, final balances |
| E08 | [Reconciliation ledger](../episodes/001/evidence/run-1/reconcile/ledger.sqlite) | Original posting #001 |
| E09 | [Reconciliation captured output](../episodes/001/evidence/run-1/reconcile/stdout.txt) | Captured child-process result |
| E10 | [Run-1 verification record](../episodes/001/evidence/run-1/verification.json) | Fixture and event digests, common-prefix assertion |
| E11 | [Recorded run-2](../episodes/001/evidence/run-2) | Second original run and persisted evidence |
| E12 | [Original experiment source](../episodes/001/run.py) | Transaction, injection, policy, and query implementation |
| E13 | [Preserved v0.1.0 manifest](../history/v0.1.0-SHA256SUMS.txt) | Original artifact identities |

The fixture SHA-256 is `678c34f4de070f1fed98cd6aa84452a7a0e6488127a6c3dadd1b5749bd999080`.

The retry event SHA-256 is `59f9a34043a80e6d5d83adaf4fe813398fc6a26dcfd8a5b87f5daf1fab705be7`.

The reconciliation event SHA-256 is `aa0135f12621f2e6d32eeaf517052cee7921c747197d02d053007055b246b713`.

## Findings

### F01 — Retry creates a duplicate committed effect

The caller classifies a timeout as FAILED at retry event 7. It re-enters SUBMITTED at event 8 and submits the same PAY-001 instruction at event 9. Event 10 and ledger row #002 show a second committed effect. Payer balance ends at 30,000 cents and shop balance at 20,000 cents.

### F02 — The modeled UNKNOWN path resolves the original operation

The reconciliation caller enters UNKNOWN at event 7. The query at event 8 matches posting #001 by task, source, destination, currency, and amount. Event 9 records SUCCEEDED. The ledger contains one posting and payer balance remains 40,000 cents.

### F03 — Caller completion alone is insufficient evidence of execution count

Both result summaries report SUCCEEDED. Distinguishing the outcomes requires submission, posting, and balance evidence. A completion flag alone omits the duplicate-effect finding.

### F04 — The resolution depends on the observation contract

The successful lookup depends on an intact, available authoritative ledger and an exact operation match. This experiment supplies those conditions. It does not determine how the policy should release authority or act when no trustworthy outcome evidence is available.

## Recommendations

1. Preserve an explicit unknown outcome when a timeout follows a possible commit.
2. Bind reconciliation to the original operation identity and inspect authoritative effect evidence before authorizing a resend.
3. For an external system, establish its own operation-identity, replay-handling, observation, retention, and concurrency contracts before applying this model.
4. Verify business effects alongside caller state, including posting count and balance movement.
5. Treat unavailable, partial, or ambiguous status evidence as a separate unresolved case requiring an agreed decision policy.

These recommendations arise from the demonstrated failure mechanism. Their implementation in any external system requires a separately scoped review.

## Applicability and Limitations

The demonstrated result applies to the supplied local reference model, serial execution, one post-commit receipt-loss injection, and a readable ledger. It provides no measurements of external payment services or production deployments.

Coverage excludes concurrent writers, process-crash recovery, delayed execution, lost ledger continuity, revoked authority, real identities, adversarial evidence, physical safety, and real financial or chain activity. These cases require their own experiments.

The records and hashes support reproducibility and consistency within the publisher's trust boundary. They do not provide an independent provenance signature or an external assessor attestation.

A current Owner-accepted non-production engineering baseline exists. This report reviews the standalone public experiment. It performs no verification of that baseline's payment applicability.

## Reproduction and Decision Use

Follow the [repository reproduction guide](../README.md#reproduction-guide). Successful verification should preserve the original common trace and produce two retry postings and one reconciliation posting.

The report can inform a review of timeout interpretation and effect observation. Production acceptance requires system-specific evidence, an agreed scope, and explicit operational authorization.

[Independent Verification — LLORIX](https://www.llorix.com)
