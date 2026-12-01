#!/usr/bin/env python3
"""The benchmark program in several builds, side by side: each build is a revision of this repository and a compiler.

usage: MSSQL_CONNECTION='Server=…;…' python3 tools/bench-builds.py [--rounds 5] [--only rows,json] [--work DIR] \
           NAME=REVISION:CEESAFEC NAME=REVISION:CEESAFEC …

  e.g. old=ae4b5fa:$HOME/.ceesafe/bin/ceesafec-0.95.37 new=HEAD:ceesafec

Each build exports the revision (git archive; the working tree is left alone) into --work and builds
benchmarks/ceesafe there with its compiler. Then every scenario runs once per build per round, the order rotating each
round, and the table gives each build's median CPU per timed iteration (benchmarks/run.py measures it the same way)
and the ratio of each build to the first. Every build must read the same values.
"""
import argparse
import os
import statistics
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "benchmarks"))
from run import SCENARIOS, parse, timed  # noqa: E402


def build(work, name, revision, ceesafec):
    tree = os.path.join(work, name)
    os.makedirs(tree, exist_ok=True)
    archive = subprocess.run(["git", "-C", ROOT, "archive", revision], check=True, capture_output=True).stdout
    subprocess.run(["tar", "-x", "-C", tree], input=archive, check=True)
    bench = os.path.join(tree, "benchmarks", "ceesafe")
    subprocess.run([ceesafec, "build"], cwd=bench, check=True, stdout=subprocess.DEVNULL)
    version = subprocess.run([ceesafec, "--version"], check=True, capture_output=True, text=True).stdout.strip()
    return os.path.join(bench, "out", "bench"), version


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rounds", type=int, default=5)
    parser.add_argument("--only", default="")
    parser.add_argument("--work", default="")
    parser.add_argument("builds", nargs="+")
    args = parser.parse_args()
    if "MSSQL_CONNECTION" not in os.environ:
        sys.exit("set MSSQL_CONNECTION")
    work = args.work or tempfile.mkdtemp(prefix="bench-builds-")
    builds = {}
    for spec in args.builds:
        name, rest = spec.split("=", 1)
        revision, ceesafec = rest.split(":", 1)
        builds[name] = build(work, name, revision, os.path.expanduser(ceesafec))
        print(f"{name}: {revision} with {builds[name][1]}", file=sys.stderr)
    names = list(builds)
    scenarios = [n for n in SCENARIOS if not args.only or n in args.only.split(",")]
    lines = ["| Scenario | " + " | ".join(names) + " | " + " | ".join(f"{names[0]} ÷ {n}" for n in names[1:]) + " |",
             "|---|" + "---:|" * (2 * len(names) - 1)]
    for scenario in scenarios:
        warmup, iterations, _ = SCENARIOS[scenario]
        cpu = {n: [] for n in names}
        checks = set()
        for r in range(args.rounds):
            order = names[r % len(names):] + names[:r % len(names)]
            for n in order:
                out, _, _ = timed([builds[n][0], scenario, str(warmup), str(iterations)])
                _, check, loop_cpu = parse(out)
                cpu[n].append(loop_cpu / iterations / 1e6)
                checks.add(check)
            print(f"{scenario}: round {r + 1} of {args.rounds}", file=sys.stderr)
        if len(checks) != 1:
            sys.exit(f"{scenario}: the builds read different values: {sorted(map(str, checks))}")
        medians = {n: statistics.median(cpu[n]) for n in names}
        ratios = [medians[names[0]] / medians[n] for n in names[1:]]
        lines.append(f"| `{scenario}` | " + " | ".join(f"{medians[n]:.2f} ms" for n in names) + " | "
                     + " | ".join(f"{x:.2f}x" for x in ratios) + " |")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
