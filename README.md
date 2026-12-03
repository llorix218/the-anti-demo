# The Anti-Demo · Episode 001

An external action commits, but its response never reaches the caller. If the caller retries after the timeout, the same action can happen twice. Use this local fault harness to see whether your caller resends the action or preserves the unknown outcome.

**[Watch the 26-second Episode 001 film](episodes/001/media/Episode-001.mp4)**

## Quickstart

Prerequisite is Python 3.12 or later. From the extracted source or repository root, run one command. Use `python3` wherever your installation uses that name. The demo uses the standard library and runs offline.

```sh
python -I -B episodes/001/harness/probe.py
```

```text
Episode 001 | Synthetic commit, then lost response
FAIL retry.py | commits=2 | outcome=succeeded
  A repeat submission committed the same action again.
  A lost response leaves the caller without a confirmed outcome.
PASS keep_unknown.py | commits=1 | outcome=unknown
Demo PASS | expected one failing caller and one passing caller
```

`retry.py` intentionally fails the case. `keep_unknown.py` makes one submission and returns `unknown` on timeout. The overall demo exits 0 when both outcomes match those expectations. Run each caller individually to get a case-specific exit code. Add `--json` for the event sequence, commit count, outcome, and finding codes.

```sh
python -I -B episodes/001/harness/probe.py --adapter episodes/001/harness/examples/retry.py --json
python -I -B episodes/001/harness/probe.py --adapter episodes/001/harness/examples/keep_unknown.py --json
```

The first exits 1 and the second exits 0. Adapter errors exit 2. These commands print JSON to stdout. Redirect it to a file for tooling.

![Two simulated receipts for one payment instruction](episodes/001/media/Episode-001-preview.png)

## Try a local caller

Create `runs/my_caller.py` (create the `runs` directory first) with one entry point. Copy the example or route your own synthetic caller through the supplied callback.

```python
def call(submit):
    try:
        submit()
    except TimeoutError:
        return "unknown"
    return "succeeded"
```

```sh
python -I -B episodes/001/harness/probe.py --adapter runs/my_caller.py --json
```

Use a trusted local Python file and a synchronous caller. `submit()` takes no arguments and represents the same synthetic action every time. Its first call increments the mock's commit counter, then raises `TimeoutError`. Any later call increments the same counter and returns normally. The caller returns `"unknown"`, `"succeeded"`, or `"failed"`. The test passes when the lost response occurs, only one effect commits, and the caller reports `"unknown"`. The adapter runs with your Python process permissions. Use it with local mocks and keep connections to real services out of the adapter.

## Original experiment and evidence

The [original Episode 001](episodes/001/README.md) uses a local SQLite ledger to illustrate a simulated payment. The retry run creates two postings. The lookup run observes a single posting in the intact ledger. See the [original film](episodes/001/media/Episode-001.mp4), [recorded evidence](episodes/001/evidence), and [original public release commit](https://github.com/llorix218/the-anti-demo/tree/320d5383de4b89fb37162f11bc5684da7b513d33).

To verify the release files and reproduce the original experiment, use a fresh output directory each time. The comparison checks trace and summary bytes and logical database contents.

```sh
python -I -B verify.py
python -I -B episodes/001/run.py runs/episode-001
python -I -B verify.py --run runs/episode-001
python -I -B episodes/001/harness/test_probe.py -v
```

The release verifier checks the exact file set as well as hashes. Keep custom adapters and outputs under `runs/` or outside the checkout.

## What a pass means

The caller preserved uncertainty and avoided a second effect in one serial, in-process synthetic case. The mock counter resets on each run. This harness covers the caller's immediate timeout decision. Recovery, status lookup, reconciliation, authority, crashes, concurrency, real transports, and exactly-once delivery are outside this harness. The original experiment has its own narrower SQLite assumptions. These results provide local synthetic evidence only. They establish no production behavior and use no LLORIX Core runtime.

## License and media rights

The code, documentation, fixtures, and simulation evidence use the [MIT License](LICENSE). The LLORIX brand and media have separate reserved rights. [Rights and licensing scope](RIGHTS.md)

## Independent verification services

The free harness runs locally without an account or contact with LLORIX. LLORIX can discuss paid, case-specific offline verification under a separately agreed scope. [Independent verification services](https://github.com/llorix218/robot-release-check#reviewing-a-real-deployment) · [Email LLORIX](mailto:llorix218@gmail.com) · [LLORIX website](https://www.llorix.com)
