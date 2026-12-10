"""Run the Week 2 pipeline verification, expected-vs-predicted clause analysis, evaluation, and tests.

Usage:
    python I_pipeline_and_optimization/I6_run_week2.py [--live]
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true", help="Use configured live LLM providers instead of --local")
    args = ap.parse_args(argv)

    local_flag = [] if args.live else ["--local"]
    steps = [
        ("Clause Analysis (real 4 PDFs)", [sys.executable, "J_eval_week2_and_analysis/J2_analyze_clauses.py", "--dataset", "real", *local_flag]),
        ("Clause Analysis (40 synthetic + 4 real)", [sys.executable, "J_eval_week2_and_analysis/J2_analyze_clauses.py", "--dataset", "all", *local_flag]),
        ("Week 2 Evaluation & Optimization", [sys.executable, "J_eval_week2_and_analysis/J3_eval_week2.py", "--dataset", "all", *local_flag]),
        ("Tests (Week 1 + Week 2 pytest)", [sys.executable, "-m", "pytest", "-q"]),
    ]
    for title, cmd in steps:
        print(f"\n=== {title} ===")
        if subprocess.run(cmd, cwd=ROOT).returncode != 0:
            sys.exit(f"FAILED: {title}")
    print("\nWeek 2 pipeline finished OK")


if __name__ == "__main__":
    main()
