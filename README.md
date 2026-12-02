# LLORIX Execution Verification Research

**THE ANTI-DEMO**

![Execution verification research, with authority, execution, and observation checkpoints](assets/research-overview.png)

## Research Overview

LLORIX THE ANTI-DEMO publishes bounded execution-failure experiments with inspectable code, raw event logs, persisted effect records, and reproduction instructions.

The research asks how a caller distinguishes an intended action, an attempted action, and an observed effect when execution is uncertain. Each published result belongs to its stated model and fault conditions.

**Independent Reference Model / Simulated Environment / Non-production Research**

## Published Experiments

### Episode 001 — One payment. Charged twice.

A simulated $100 payment commits successfully. Its receipt is lost. A caller treats the timeout as failure and retries the same instruction. The ledger records two payments.

A second caller enters `UNKNOWN`, queries the original operation, and confirms the existing posting. The ledger records one payment.

| Caller strategy | Ledger postings | Payer balance | Merchant balance |
| --- | --- | --- | --- |
| Timeout → FAILED → retry | 2 × $100 | $500 → $400 → $300 | $0 → $100 → $200 |
| Timeout → UNKNOWN → lookup | 1 × $100 | $500 → $400 | $0 → $100 |

Both callers end in `SUCCEEDED`. Their ledgers record different effects.

[Read the experiment](episodes/001/README.md) · [Watch the 26-second film](episodes/001/media/Episode-001.mp4) · [Inspect original evidence](episodes/001/evidence) · [Published v0.1.0](https://github.com/llorix218/the-anti-demo/releases/tag/v0.1.0)

Episode 001 is the only published executable experiment. It demonstrates duplicate execution and unknown-outcome handling under one post-commit receipt-loss fault.

## Execution Failure Taxonomy

| Research direction | Failure being investigated | Evidence status |
| --- | --- | --- |
| Duplicate Execution | A repeated instruction produces an additional effect | Episode 001 published, bounded receipt-loss scenario |
| Revoked Authority | Authority changes between approval and effect | PLANNED |
| Crash Recovery | A process restarts with unfinished execution state | PLANNED |
| Concurrent Execution | Multiple workers contend for one intended effect | PLANNED |
| Evidence Drift | Recorded evidence no longer represents the relevant state | PLANNED |
| Unknown Outcome | The caller lacks a conclusive result | Episode 001 published, intact-ledger lookup only |
| Broken Handoff | Responsibility or authorization is lost across participants | PLANNED |

The [research direction index](research/README.md) defines the proposed questions. Broader unknown-outcome and duplicate-execution scenarios remain planned.

## Experimental Methodology

Each executable comparison declares its input fixture, intended authorization, initial state, failure location, observer assumptions, and outcome assertions.

Episode 001 runs its two policies in separate child processes and separate SQLite databases. Both consume the same fixture. The first six events are identical, through commit, receipt loss, and timeout. The caller policies diverge after that shared prefix.

The ledger records balances and postings transactionally. The experiment records what the caller attempted and how it classified the outcome. Review compares those event records with the persisted effect records.

The intended authorization covers one logical payment. The simulator checks request identity and fields while accepting repeated submissions. This assumption permits the retry failure under test.

## Reproduction Guide

Use Python 3.12 or later and Git. The Python experiment and verification commands use the standard library. From the repository root, run the following commands.

```sh
python -I -B verify.py
python -I -B tools/check_history.py
python -I -B episodes/001/run.py runs/episode-001
python -I -B verify.py --run runs/episode-001
python -I -B tests/test_verification.py
```

The experiment output directory must be new. Choose a different directory name for another run. A failed run retains its output for inspection. The historical Git check requires a clone containing tag `v0.1.0`. A source ZIP can run the other four commands.

The checked-in [GitHub Actions workflow](.github/workflows/verification.yml) defines these checks on Windows and Ubuntu with Python 3.12. Its hosted execution status is available from the repository Actions tab after an authorized publication. Local execution results accompany the Owner review package.

## Evidence Verification

`verify.py` checks the complete current file set and SHA-256 hashes, the preserved historical artifact hashes, SQLite integrity, state transitions, operation identity, event and ledger agreement, captured output, and verification-report contents.

The root [SHA256SUMS.txt](SHA256SUMS.txt) covers all current public files except itself. `.git/` and the designated `runs/` output directory are excluded. Fresh run events and summaries must match the published evidence byte for byte. Fresh databases are compared by logical content because SQLite file encodings can vary across versions.

[The v0.1.0 manifest](history/v0.1.0-SHA256SUMS.txt) is retained verbatim. Historical source, fixture, media, and recorded evidence remain bound to that release. The history check also verifies the retained tag and original manifest against Git.

Negative tests corrupt isolated temporary copies. They exercise missing files, changed contents, additional files, event/ledger disagreement, an incorrect report, and ledger corruption. Recomputing an input digest is insufficient to satisfy the semantic checks.

Hashes support integrity checking when obtained through a trusted channel. An internally consistent bundle alone does not establish who produced it or whether an external system behaved as claimed.

## Sample Verification Report

The [Episode 001 Independent Verification Report](reports/EPISODE_001_INDEPENDENT_VERIFICATION_REPORT.md) provides the verification scope, assumptions, invariants, evidence references, findings, and recommendations using this experiment's original records.

**Independent Reference Model / Simulated Environment / Non-production Sample Report**

It is an LLORIX-authored public sample. It has no named customer, commercial commission, or external assessor attestation.

## Research Boundaries

Episode 001 uses local, serial execution with an intact, available authoritative ledger. Real payment networks, concurrent writers, lost ledger continuity, crash recovery, adversarial evidence, and global exactly-once guarantees are outside its tested scope.

At Episode 001 creation, the reviewed accepted implementation had a fixed sensor/read-only operation profile. That historical scope assessment motivated the standalone payment model.

The Human Owner identifies a current accepted non-production engineering baseline. This public-repository upgrade performs no mainline engineering verification. Payment-scenario support and real-network applicability of that baseline require separate evidence and authorization.

This repository publishes an independent model. Its tests establish the behavior of its supplied code and fixture. The research direction index describes proposed work.

## Commercial Independent Verification

LLORIX accepts inquiries about scoped execution-verification engagements. A proposed review should identify the operation, authorization boundary, failure model, available evidence, and decision the review must support.

A potential scope can include an agreed test matrix, controlled fault injection, evidence review, reproducible findings, and a written report. Deliverables and access requirements are agreed for each engagement. The sample report illustrates the format using the public simulation.

[Independent Verification — LLORIX](https://www.llorix.com)

## License and Rights

The experiment code, documentation, input fixture, and simulation evidence use the [MIT License](LICENSE). LLORIX brand rights, the film, soundtrack, preview image, and research visual assets have separate reserved rights in [RIGHTS.md](RIGHTS.md).
