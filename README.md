# One payment. Charged twice.

**LLORIX THE ANTI-DEMO · Episode 001**

A simulated $100 payment commits successfully. Its receipt is lost. A caller treats the timeout as failure and retries the same instruction. The ledger records two payments.

A second caller enters `UNKNOWN`, looks up the original operation, and confirms the existing posting. The ledger records one payment.

**Independent reference model · Simulated environment · No real funds · Bounded, non-production experiment**

![Two simulated receipts for one payment instruction](episodes/001/media/Episode-001-preview.png)

[Watch the 26-second film](episodes/001/media/Episode-001.mp4)
· [Experiment and limitations](episodes/001/README.md)
· [Raw execution evidence](episodes/001/evidence)

| Caller strategy | Ledger postings | Payer balance | Merchant balance |
| --- | --- | --- | --- |
| Timeout → FAILED → retry | 2 × $100 | $500 → $400 → $300 | $0 → $100 → $200 |
| Timeout → UNKNOWN → lookup | 1 × $100 | $500 → $400 | $0 → $100 |

Both callers end in `SUCCEEDED`. Their ledgers tell different stories.

## Reproduce Episode 001

Use Python 3.12 or later. The experiment and verifier use the Python standard library. Run these commands from the repository root.

```sh
python -I -B verify.py
python -I -B episodes/001/run.py runs/episode-001
python -I -B verify.py --run runs/episode-001
```

The run directory must be new. Use a different name for subsequent runs. The experiment starts two isolated child processes with separate SQLite ledgers, then checks the common fault trace, submissions, state transitions, postings, lookup result, and balances.

The final command compares the fresh run with the published evidence. Success prints `PASS` and exits with status 0. A mismatch exits with status 1.

## Evidence

The repository includes the original experiment source, shared input fixture, two recorded runs, JSONL event logs, result summaries, SQLite ledgers, and the MP4 and preview image.

`SHA256SUMS.txt` binds every public file except itself. The verifier checks the exact file set as well as file contents. Local `.git/` metadata and the designated `runs/` output directory are excluded. File hashes support integrity checking when obtained through a trusted channel.

## Scope

The endpoint is an in-process simulator backed by local SQLite. It accepts repeated submissions with the same task ID. The injected fault drops the first receipt after the ledger transaction commits.

Reconciliation reads the intact authoritative ledger using the original task, source, destination, currency, and amount. One matching committed posting permits the caller to move from `UNKNOWN` to `SUCCEEDED`.

This episode provides evidence for this specific fault and these two caller policies. It covers a local, serial experiment with an available ledger. Production payment systems, concurrent writers, unreliable status lookup, delayed execution, crashes during reconciliation, adversarial evidence, and global exactly-once guarantees are outside its tested scope.

The code is an independently implemented reference model. Accepted LLORIX Core has a bounded operation profile that does not admit this payment scenario. No Core runtime executes in this experiment. The original source is preserved without importing internal code.

## License and media rights

The experiment code, documentation, input fixture, and simulation evidence are
available under the [MIT License](LICENSE). LLORIX brand rights and the video,
soundtrack, preview image, and other visual assets have separate reserved rights
described in [Rights and licensing scope](RIGHTS.md).

## Independent Verification

For commercial cooperation and independent verification inquiries, visit [Independent Verification — LLORIX](https://www.llorix.com).
