"""Offline receipt-loss experiment. Usage: python run.py NEW_DIRECTORY"""
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys

HERE = Path(__file__).resolve().parent
MODES = ("retry", "reconcile")


def save(path, value):
    path.write_bytes((json.dumps(value, indent=2) + "\n").encode())


def run_worker(mode, folder):
    spec = json.loads((HERE / "fixture.json").read_bytes())
    intent = dict(spec["authorized_intent"])
    db = sqlite3.connect(folder / "ledger.sqlite")
    db.executescript("""
        CREATE TABLE accounts(name TEXT PRIMARY KEY, cents INTEGER NOT NULL CHECK(cents>=0));
        CREATE TABLE postings(id INTEGER PRIMARY KEY, task TEXT, src TEXT, dst TEXT, currency TEXT, cents INTEGER);
    """)
    with db:
        db.executemany("INSERT INTO accounts VALUES (?,?)", spec["opening_cents"].items())
    log = []
    state = "READY"

    def balances():
        return dict(db.execute("SELECT name,cents FROM accounts ORDER BY name"))

    def emit(event, **details):
        log.append(dict(seq=len(log)+1, event=event, task=intent["task"], **details))

    def transition(next_state):
        nonlocal state
        emit("state", before=state, after=next_state)
        state = next_state

    def submit(request):
        # Scope binds the logical instruction. This endpoint has no replay filter.
        if request != spec["authorized_intent"]:
            raise ValueError("outside grant")
        emit("submit", request=request)
        before = balances()
        values = tuple(request[k] for k in ("task", "from", "to", "currency", "cents"))
        with db:
            db.execute("UPDATE accounts SET cents=cents-? WHERE name=?", (request["cents"], request["from"]))
            db.execute("UPDATE accounts SET cents=cents+? WHERE name=?", (request["cents"], request["to"]))
            posting = db.execute("INSERT INTO postings(task,src,dst,currency,cents) VALUES (?,?,?,?,?)", values).lastrowid
        emit("commit", posting=posting, before=before, after=balances())
        if posting == spec["drop_receipt_after_commit_number"]:
            emit("receipt_dropped", posting=posting)
            raise TimeoutError
        emit("receipt_received", posting=posting)

    emit("open", balances=balances(), scope=spec["authorized_intent"])
    transition("SUBMITTED")
    try:
        submit(intent)
    except TimeoutError:
        emit("timeout")
        if mode == "retry":
            transition("FAILED")
            transition("SUBMITTED")
            submit(intent)
            transition("SUCCEEDED")
        else:
            transition("UNKNOWN")
            # Fresh read-only connection to the authoritative local ledger.
            with sqlite3.connect((folder / "ledger.sqlite").resolve().as_uri()+"?mode=ro", uri=True) as reader:
                matches = reader.execute("SELECT id FROM postings WHERE task=? AND src=? AND dst=? AND currency=? AND cents=?",
                    tuple(intent[k] for k in ("task", "from", "to", "currency", "cents"))).fetchall()
            reader.close()
            emit("status_lookup", matching_postings=[row[0] for row in matches])
            if len(matches) == 1:
                transition("SUCCEEDED")
    summary = dict(mode=mode, state=state, balances=balances(),
                   postings=db.execute("SELECT count(*) FROM postings").fetchone()[0])
    db.close()
    (folder / "events.jsonl").write_bytes("".join(json.dumps(row)+"\n" for row in log).encode())
    save(folder / "result.json", summary)
    print(json.dumps(summary))


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def reproduce(out):
    out.mkdir(parents=True)
    traces = {}
    for mode in MODES:
        folder = out / mode
        folder.mkdir()
        process = subprocess.run([sys.executable, "-I", "-B", str(HERE/"run.py"), "--worker", mode, str(folder.resolve())],
                                 cwd=folder, capture_output=True, check=True)
        (folder/"stdout.txt").write_bytes(process.stdout.replace(b"\r\n", b"\n"))
        log = [json.loads(line) for line in (folder/"events.jsonl").read_bytes().splitlines()]
        traces[mode] = log
        states = [e["after"] for e in log if e["event"]=="state"]
        retry = mode == "retry"
        count = 2 if retry else 1
        check(states == (["SUBMITTED","FAILED","SUBMITTED","SUCCEEDED"] if retry else ["SUBMITTED","UNKNOWN","SUCCEEDED"]), "states")
        check(sum(e["event"]=="submit" for e in log)==count, "submissions")
        lookups = [e["matching_postings"] for e in log if e["event"]=="status_lookup"]
        check(lookups == ([] if retry else [[1]]), "reconciliation evidence")
        with sqlite3.connect(folder/"ledger.sqlite") as db:
            rows = db.execute("SELECT task,src,dst,currency,cents FROM postings ORDER BY id").fetchall()
            check(rows == [("PAY-001","payer","shop","USD",10000)]*count, "postings")
            check(dict(db.execute("SELECT * FROM accounts")) == {"payer":50000-count*10000,"shop":count*10000}, "balances")
        check([e["event"] for e in log[:6]] == ["open","state","submit","commit","receipt_dropped","timeout"], "fault order")
    check(traces["retry"][:6] == traces["reconcile"][:6], "unequal pre-decision trace")
    report = {"checks":"PASS","common_prefix_events":6,"fixture_sha256":hashlib.sha256((HERE/"fixture.json").read_bytes()).hexdigest(),
              "trace_sha256":{m:hashlib.sha256((out/m/"events.jsonl").read_bytes()).hexdigest() for m in MODES}}
    save(out/"verification.json", report)
    print(json.dumps(report))


if __name__ == "__main__":
    if len(sys.argv)==4 and sys.argv[1]=="--worker" and sys.argv[2] in MODES:
        run_worker(sys.argv[2], Path(sys.argv[3]))
    elif len(sys.argv)==2:
        reproduce(Path(sys.argv[1]))
    else:
        sys.exit("Usage: python run.py NEW_DIRECTORY")
