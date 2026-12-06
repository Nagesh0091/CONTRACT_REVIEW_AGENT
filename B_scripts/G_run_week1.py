"""Run the whole Week 1 pipeline in order. Stops at the first failing step.
    python scripts/run_week1.py"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEPS = [
    ("Step 4  validate rulebook",        [sys.executable, "B_scripts/A_validate_rulebook.py"]),
    ("Step 7  write 10 questions",       [sys.executable, "B_scripts/B_make_questions.py"]),
    ("Step 8  make 40 synthetic PDFs",   [sys.executable, "B_scripts/D_make_synthetic.py"]),
    ("Check   gold vs real contracts",   [sys.executable, "C_eval/A_score.py", "--self-test", "--contracts", "data/contracts/pdf"]),
    ("Check   gold vs synthetic",        [sys.executable, "C_eval/A_score.py", "--self-test", "--gold", "C_eval/D_synthetic_gold.json", "--contracts", "data/contracts/synthetic"]),
    ("Step 5  build index (JSONL)",      [sys.executable, "B_scripts/C_build_index.py"]),
    ("Step 9  evaluate retrieval",       [sys.executable, "C_eval/B_eval_retrieval.py", "--save", "reports/retrieval_results.json"]),
    ("Tests   pytest",                   [sys.executable, "-m", "pytest", "-q"]),
]
for title, cmd in STEPS:
    print(f"\n=== {title} ===")
    if subprocess.run(cmd, cwd=ROOT).returncode != 0:
        sys.exit(f"FAILED: {title}")
print("\nWeek 1 pipeline finished OK")
