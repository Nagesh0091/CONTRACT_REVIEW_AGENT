"""Review one contract (PDF, DOC, DOCX, PPT, PPTX, PNG, JPG) through the resumable pipeline.
    python scripts/run_pipeline.py data/contracts/synthetic/S04_marketing.pdf [--local] [--resume]
--local   no API manager (offline TF-IDF)       --resume  resume every job parked by an outage"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from G_api_and_model_routing.G1_api_manager import ApiManager   # noqa: E402
from I_pipeline_and_optimization.I1_pipeline_week1 import ContractReviewPipeline   # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("file", nargs="?")
ap.add_argument("--local", action="store_true")
ap.add_argument("--resume", action="store_true")
a = ap.parse_args()
mgr = None if a.local else ApiManager.from_files(ROOT / "config" / "providers.json", ROOT / "data" / "state" / "api_manager.db")
if mgr:
    mgr.start_monitor()
pipe = ContractReviewPipeline(mgr)
if a.resume:
    print(pipe.resume_waiting())
    sys.exit(0)
out = pipe.run(a.file)
print("job", out["job_id"], "->", out["status"], out["stages"])
if out["status"] == "done":
    for rid, r in out["outputs"]["extract"]["rules"].items():
        print(f"  {rid:<3} {r['status']:<9} clause {r['clause_id']}  (attempts {r['attempts']})")
    print("missing:", out["outputs"]["extract"]["missing_clauses"], "| injection flagged:", out["outputs"]["extract"]["injection_flagged"])
elif out["status"] == "waiting_for_provider":
    print("Paused, not lost. It resumes with:  python scripts/run_pipeline.py --resume")
