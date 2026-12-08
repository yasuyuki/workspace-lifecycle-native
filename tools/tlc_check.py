"""Run TLC over a model's configurations and mutants and compare each outcome with its expectation.

Exit 0 when every configuration matches its expectation (and, with --mutants, every
mutant breaks its expected rule); 1 on mismatch; 2 when TLC cannot run.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

TLC_VERSION = "TLC2 Version 2.19 of 08 August 2024"
TLA2TOOLS_SHA256 = "936a262061c914694dfd669a543be24573c45d5aa0ff20a8b96b23d01e050e88"
TLA2TOOLS_URL = "https://github.com/tlaplus/tlaplus/releases/download/v1.7.4/tla2tools.jar"
REPO = Path(__file__).resolve().parents[1]


class TlcError(Exception):
    pass


def run_tlc(java: str, jar: str, directory: Path, spec: str, config: str) -> dict:
    with tempfile.TemporaryDirectory() as temp:
        # A separate tmpdir per run: parallel TLC runs otherwise share and clobber %TEMP%.
        proc = subprocess.run(
            [java, "-XX:+UseParallelGC", "-Djava.io.tmpdir=" + temp, "-cp", jar, "tlc2.TLC",
             "-workers", "1", "-deadlock", "-metadir", str(Path(temp) / "meta"),
             "-config", config + ".cfg", spec],
            cwd=directory, capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
    out = proc.stdout + proc.stderr
    if TLC_VERSION not in out:
        raise TlcError(json.dumps({"error": "expected " + TLC_VERSION, "output": out[-2000:]}))
    violated = re.search(r"(?:Invariant|Action property) (\w+) is violated", out)
    if violated:
        return {"violated": violated.group(1), "path": re.findall(r"^State \d+: <(\w+)", out, re.M)}
    if "Model checking completed. No error has been found." in out:
        states = re.search(r"states generated, (\d+) distinct states found", out)
        return {"violated": None, "distinct_states": int(states.group(1)) if states else None}
    raise TlcError(json.dumps({"error": "TLC did not finish", "config": config, "output": out[-3000:]}))


def changed_since_sync(skill: Path, covered: list) -> list:
    """Covered source files changed after the last commit that touched the skill."""
    sync = subprocess.run(["git", "log", "-1", "--format=%H", "--", str(skill)],
                          cwd=REPO, capture_output=True, text=True, check=True).stdout.strip()
    names = subprocess.run(["git", "diff", "--name-only", sync, "--", *covered],
                           cwd=REPO, capture_output=True, text=True, check=True).stdout.split()
    return [sync, names]


def main(*, doc: str, model: Path, spec: str, expected: dict, mutants: list = (), covered: list = ()) -> int:
    """expected maps config name to the rule it must break, or None when every rule holds.
    mutants are (name, code location, config, expected rule, original TLA+ text, broken TLA+ text)."""
    parser = argparse.ArgumentParser(description=doc)
    parser.add_argument("--java", default=os.environ.get("JAVA") or shutil.which("java"))
    parser.add_argument("--tla2tools", default=os.environ.get("TLA2TOOLS"))
    parser.add_argument("--mutants", action="store_true", help="also verify each mutant breaks its rule")
    parser.add_argument("--changed", action="store_true",
                        help="only list covered source files changed since the model was last confirmed, then exit 0")
    args = parser.parse_args()
    if args.changed:
        sync, names = changed_since_sync(model.parent, list(covered))
        print(json.dumps({"sync": sync, "changed": names}))
        return 0
    if not args.java or not args.tla2tools or not Path(args.tla2tools).is_file():
        print(json.dumps({"error": "pass --java and --tla2tools, or set JAVA and TLA2TOOLS", "tla2tools": TLA2TOOLS_URL}))
        return 2
    digest = hashlib.sha256(Path(args.tla2tools).read_bytes()).hexdigest()
    if digest != TLA2TOOLS_SHA256:
        print(json.dumps({"error": "tla2tools.jar is not TLA+ v1.7.4", "sha256": digest, "tla2tools": TLA2TOOLS_URL}))
        return 2

    ok = True
    try:
        for config, rule in expected.items():
            result = run_tlc(args.java, args.tla2tools, model, spec, config)
            match = result["violated"] == rule
            ok &= match
            print(json.dumps({"config": config, "expected": rule, "match": match, **result}))
        if args.mutants:
            for name, code, config, rule, old, new in mutants:
                with tempfile.TemporaryDirectory() as temp:
                    copy = Path(temp)
                    for path in model.iterdir():
                        if path.is_file():
                            shutil.copy(path, copy)
                    text = (copy / spec).read_text(encoding="utf-8")
                    if text.count(old) != 1:
                        print(json.dumps({"mutant": name, "error": "model text not found once; update MUTANTS"}))
                        ok = False
                        continue
                    (copy / spec).write_bytes(text.replace(old, new, 1).encode("utf-8"))
                    result = run_tlc(args.java, args.tla2tools, copy, spec, config)
                caught = result["violated"] == rule
                ok &= caught
                print(json.dumps({"mutant": name, "code": code, "config": config, "expected": rule, "caught": caught, **result}))
    except TlcError as error:
        print(error)
        return 2
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit("import this module from a model's scripts/check.py")
