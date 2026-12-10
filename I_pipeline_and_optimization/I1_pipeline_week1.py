"""Contract review pipeline (Week 1 stages) running on durable, resumable jobs.

    from pipeline import ContractReviewPipeline
    pipe = ContractReviewPipeline(manager)               # manager=None -> everything runs locally
    out = pipe.run("data/contracts/pdf/N2_consulting_mixed_with_injection.pdf")
    out["status"]                    # done | waiting_for_provider | failed
    out["outputs"]["extract"]        # one chunk per rule (10 rules)

Stages (each is checkpointed; a restart resumes after the last finished one):
    validate -> parse (document pool, OCR pool for images/scans) -> chunk -> extract (embeddings pool)
Week 2 adds `risk` (LLM pool), `summarize`, `verify`; Week 3 adds `report`. Just append Stage objects.
"""
import hashlib
import io
import json
from pathlib import Path

from A_parsing import A2_file_parser as file_parser
from A_parsing import A1_security as security
from G_api_and_model_routing.G1_api_manager import JobRunner, NoProviderAvailable, Stage, StateStore
from D_retrieval_and_extraction.D2_extraction import extract_all
from B_chunking.B2_ingest import ingest_parsed
from D_retrieval_and_extraction.D1_retrieval import ManagedEmbedder, Retriever, TfidfEmbedder
from C_rulebook.C1_rulebook import load_rulebook

ROOT = Path(__file__).resolve().parents[1]


class ContractReviewPipeline:
    def __init__(self, manager=None, rulebook=None, questions=None, method="hybrid", store=None):
        self.manager = manager
        self.store = store or (manager.store if manager else StateStore())
        self.runner = JobRunner(self.store, clock=manager.clock if manager else __import__("time").time)
        self.rb = rulebook or load_rulebook()
        self.questions = questions or json.loads((ROOT / "data/questions/questions.json").read_text(encoding="utf-8"))
        self.method = method

    # ---------------------------------------------------------------- stages
    def _validate(self, ctx):
        path = Path(ctx["_meta"]["path"])
        ext = security.validate_upload(path)
        return {"file_name": security.sanitize_filename(path.name), "ext": ext,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}

    def _ocr_func(self, job_id):
        if not self.manager:
            return None

        def ocr(image):
            buf = io.BytesIO()
            image.convert("RGB").save(buf, "PNG")
            return self.manager.call("ocr", "ocr_image", {"image_png": buf.getvalue()}, job_id=job_id).data["text"]
        return ocr

    def _parse(self, ctx):
        meta, job_id = ctx["_meta"], ctx["_meta"]["job_id"]
        needs_ocr = ctx["validate"]["ext"] in (".png", ".jpg", ".jpeg") or meta.get("enable_ocr", False)
        payload = {"path": meta["path"], "enable_ocr": meta.get("enable_ocr", False),
                   "ocr_func": self._ocr_func(job_id) if needs_ocr else None}
        if self.manager:
            data = self.manager.call("document", "parse", payload, job_id=job_id).data
        else:
            data = file_parser.parse_file(meta["path"], enable_ocr=payload["enable_ocr"], ocr_func=None)
        if "file_hash" not in data:                                  # result of a cloud parser
            data = file_parser.build_result(meta["path"], Path(meta["path"]).name, ctx["validate"]["ext"], data["content"])
        return data

    def _chunk(self, ctx):
        doc = ingest_parsed(ctx["parse"], ctx["_meta"]["job_id"])
        return {k: doc[k] for k in ("doc_id", "file_name", "file_hash", "full_text", "chunks", "quarantined",
                                    "skipped", "injection_flagged")}

    def _extract(self, ctx):
        job_id = ctx["_meta"]["job_id"]
        chunks = ctx["chunk"]["chunks"]
        if not chunks:                          # nothing readable / no numbered clauses: report, don't crash
            return {"rules": {r["id"]: {"rule_id": r["id"], "status": "not_found", "clause_id": None, "text": None,
                                        "attempts": 0, "log": [], "keyword_in_text": False} for r in self.rb["rules"]},
                    "missing_clauses": [r["id"] for r in self.rb["rules"]], "retrieval_degraded": False,
                    "injection_flagged": ctx["chunk"]["injection_flagged"], "quarantined": ctx["chunk"]["quarantined"],
                    "warning": "No numbered clauses were found in this document."}
        if self.manager and self.method != "bm25":
            embedder = ManagedEmbedder(self.manager, job_id=job_id)
        else:
            embedder = TfidfEmbedder().fit([c["index_text"] for c in chunks])
        retriever = Retriever(chunks, self.method, embedder)
        found = extract_all(retriever, self.rb, self.questions, ctx["chunk"]["full_text"])
        return {"rules": {rid: r.to_dict() for rid, r in found.items()},
                "missing_clauses": [rid for rid, r in found.items() if r.status == "not_found"],
                "retrieval_degraded": retriever.degraded,
                "injection_flagged": ctx["chunk"]["injection_flagged"],
                "quarantined": ctx["chunk"]["quarantined"]}

    def stages(self):
        return [Stage("validate", self._validate), Stage("parse", self._parse),
                Stage("chunk", self._chunk), Stage("extract", self._extract)]

    # ---------------------------------------------------------------- public API
    def run(self, path, job_id=None, enable_ocr=False):
        path = Path(path)
        job_id = job_id or hashlib.sha1(f"{path.resolve()}:{path.stat().st_mtime_ns}".encode()).hexdigest()[:12]
        meta = {"path": str(path.resolve()), "job_id": job_id, "enable_ocr": enable_ocr, "method": self.method}
        return self.runner.run(job_id, self.stages(), meta=meta)

    def resume(self, job_id):
        return self.runner.run(job_id, self.stages())

    def resume_waiting(self):
        """Call periodically (or from the monitor): resumes every parked job whose wait is over."""
        return {jid: self.resume(jid)["status"] for jid in self.runner.waiting_jobs()}
