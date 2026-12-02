# Episode 001 — One payment. Charged twice.

**Independent reference model. Simulation. No real funds. Non-production validation.**

## Shared conditions

Both strategies load the same `fixture.json`.

| Condition | Value |
| --- | --- |
| Task ID | `PAY-001` |
| Logical authorization | One USD 100 payment from `payer` to `shop` |
| Initial balances | Payer 50,000 cents, shop 0 cents |
| Injected fault | Drop the receipt after commit number 1 |
| Endpoint replay handling | Repeated identical requests are accepted |
| Isolation | One child process and a new SQLite database per strategy |

Amounts use integer cents. The simulator checks the request against the authorized intent. The one-payment limit describes the intended logical authorization. The endpoint has no cumulative execution-count guard, so a duplicate request can cause an additional effect.

## Execution

The ledger debits the payer, credits the shop, and inserts a posting in one SQLite transaction. Only after that transaction commits does the fault injector raise `TimeoutError` instead of returning the receipt.

The two strategies share exactly the first six events.

```text
01 open                 payer=50000, shop=0
02 state                READY -> SUBMITTED
03 submit               PAY-001, USD 10000 cents
04 commit               posting=1, payer=40000, shop=10000
05 receipt_dropped      posting=1
06 timeout
```

The retry strategy then follows `SUBMITTED → FAILED → SUBMITTED → SUCCEEDED`. Its second submit uses the same complete instruction and creates posting #002. The final balances are payer 30,000 cents and shop 20,000 cents.

The reconciliation strategy follows `SUBMITTED → UNKNOWN → SUCCEEDED`. A fresh read-only SQLite connection queries the authoritative ledger for the original task, source, destination, currency, and amount. The query returns exactly posting #001. There is one submit, one posting, and no resend. Final balances are payer 40,000 cents and shop 10,000 cents.

## Evidence layout

Each of `evidence/run-1/` and `evidence/run-2/` contains the following files.

| File | Contents |
| --- | --- |
| `retry/events.jsonl` | Original ordered retry event log |
| `reconcile/events.jsonl` | Original ordered reconciliation event log |
| `*/ledger.sqlite` | Persisted account balances and postings |
| `*/stdout.txt` | Captured child-process output |
| `*/result.json` | Final caller state, balances, and posting count |
| `verification.json` | Common trace check and fixture/event hashes |

Both recorded runs have byte-identical event logs and summaries. The checked-in `run.py` and `fixture.json` preserve the completed experiment. Root `verify.py` checks public file integrity, SQLite integrity, ledger contents, and correspondence between the ledgers, events, summaries, and captured output.

From the repository root, reproduce with the three commands in the main README. The original run environment was Windows with Python 3.12.16 and SQLite 3.53.1. A fresh run is compared by event and summary bytes and by logical database contents. SQLite file bytes may differ across SQLite versions.

To inspect a ledger with a SQLite client, open it read-only and run the following queries.

```sql
SELECT id, task, src, dst, currency, cents FROM postings ORDER BY id;
SELECT name, cents FROM accounts ORDER BY name;
```

## Film

`media/Episode-001.mp4` is a 26-second, 1920 × 1080, 24 fps H.264 video with AAC sound. It opens with “One payment. Charged twice.” and keeps simulation and independent-model labels visible. The animation presents the recorded events. The sound is procedurally generated for the film.

## Applicability

Successful reconciliation depends on an intact, available, authoritative ledger and an exact operation match. This experiment tests one lost receipt after a successful commit, followed by a serial retry or a serial lookup. The experiment does not test concurrency, incomplete or misleading lookups, endpoint replacement, lost ledger continuity, crash recovery, real payment networks, or production operation.

At this episode's creation, the reviewed accepted implementation had a fixed sensor/read-only operation profile. That historical assessment motivated the standalone model. A current Owner-accepted non-production engineering baseline now exists. This public-repository upgrade performs no mainline engineering verification, so applicability of that baseline to payments requires separate evidence. This episode's results apply to its supplied independent model and fixture.

## Contact

[Independent Verification — LLORIX](https://www.llorix.com)
