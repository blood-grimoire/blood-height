#!/usr/bin/env python3
"""Independent cross-check for Blood Height.

A second implementation in Python of the render. It runs the
Blood binary against the court's Blood Mock (the recorded
fixture), against a denying policy, against a refused selector,
and against the live XRPL testnet node with a control this
script fetches itself.

A pinned ledger is immutable, so the live pinned case compares
the whole rendered line exactly. The live validated case takes
the sequence the spell reports and verifies its hash against a
control ledger read at that sequence.

Usage: python3 height.py check
Every line must read AGREE.
"""

import json
import os
import subprocess
import sys
import time
import urllib.request

for _k in list(os.environ):
    if "proxy" in _k.lower():
        del os.environ[_k]
os.environ["NO_PROXY"] = "*"

HERE = os.path.dirname(os.path.abspath(__file__))
MOCK = os.path.join(HERE, "..", "blood-mock", "blood_mock")
SPELL = os.path.join(HERE, "blood_height")
PORT = 8913
NODE = "http://s.altnet.rippletest.net:51234/"
PIN = 794088


def render_xrp(drops: int) -> str:
    return f"{drops // 1_000_000}.{drops % 1_000_000:06d}"


def height_line(result) -> str:
    led = result["ledger"]
    return (f"HEIGHT ledger_index={led['ledger_index']} ledger_hash={led['ledger_hash']} "
            f"parent_hash={led['parent_hash']} close_time={led['close_time']} "
            f"close_time_iso={led['close_time_iso']} total_coins_drops={led['total_coins']} "
            f"total_coins_xrp={render_xrp(int(led['total_coins']))} "
            f"account_hash={led['account_hash']} transaction_hash={led['transaction_hash']}")


def rpc(body_obj, url=NODE):
    req = urllib.request.Request(url, data=json.dumps(body_obj).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())


def run_spell(args):
    return subprocess.run([SPELL] + args, capture_output=True, text=True, timeout=60)


def report(name, ok, detail=""):
    print(f"{'AGREE' if ok else 'DISAGREE'} {name}")
    if not ok and detail:
        print(f"  {detail}")
    return ok


def kv(line):
    return dict(p.split("=", 1) for p in line.split(" ") if "=" in p)


def main():
    if len(sys.argv) != 2 or sys.argv[1] != "check":
        print("usage: python3 height.py check")
        return 2
    results = []
    recorded = json.load(open(os.path.join(HERE, "fixtures", "recorded-ledger.json")))
    want_line = height_line(recorded["result"])

    server = subprocess.Popen([MOCK, os.path.join(HERE, "fixtures", "mock-ledger.json"), str(PORT)],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        line = server.stdout.readline().strip()
        assert line == f"MOCK listening on 127.0.0.1:{PORT} fixtures=1", line
        time.sleep(0.2)
        lab_url = f"http://127.0.0.1:{PORT}/"
        proc = run_spell(["fixtures/policy-lab.txt", str(PIN), lab_url])
        lines = proc.stdout.splitlines()
        ok = (proc.returncode == 0 and len(lines) == 2 and lines[0] == want_line
              and kv(lines[1]).get("ledger_index") == str(PIN)
              and kv(lines[1]).get("validated") == "true")
        results.append(report("lab fixture height", ok, f"stdout={proc.stdout!r}"))
        proc = run_spell(["fixtures/policy-deny.txt", str(PIN), lab_url])
        results.append(report("deny before wire",
                              proc.stdout == f"DENY rule=cleartext_http url={lab_url}\n"
                              and proc.returncode == 1,
                              f"exit={proc.returncode} stdout={proc.stdout!r}"))
    finally:
        server.kill()

    proc = run_spell(["fixtures/policy-testnet.txt", "794088\"}"])
    results.append(report("bad selector refused",
                          proc.stdout.startswith("HEIGHT_ERROR error=bad_arg") and proc.returncode == 2,
                          f"exit={proc.returncode} stdout={proc.stdout!r}"))

    control = rpc({"method": "ledger", "params": [{"ledger_index": PIN}]})["result"]
    proc = run_spell(["fixtures/policy-testnet.txt", str(PIN)])
    lines = proc.stdout.splitlines()
    ok = (proc.returncode == 0 and len(lines) == 2 and lines[0] == height_line(control))
    results.append(report("live pinned ledger", ok, f"stdout={proc.stdout!r}"))

    proc = run_spell(["fixtures/policy-testnet.txt"])
    lines = proc.stdout.splitlines()
    if proc.returncode != 0 or len(lines) != 2:
        results.append(report("live validated ledger", False, f"stdout={proc.stdout!r}"))
    else:
        got = kv(lines[0][len("HEIGHT "):])
        led = rpc({"method": "ledger",
                   "params": [{"ledger_index": int(got["ledger_index"])}]})["result"]
        ok = led["ledger_hash"] == got["ledger_hash"]
        results.append(report("live validated ledger", ok, f"got={got}"))

    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
