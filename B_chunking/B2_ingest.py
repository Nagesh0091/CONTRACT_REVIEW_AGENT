"""RAG ingestion (Week 1, step 5): contract file -> clean, searchable chunk records.

    from ingest import ingest_file, ingest_folder, save_jsonl

    doc = ingest_file("data/contracts/pdf/N2_consulting_mixed_with_injection.pdf")
    doc["chunks"]        # clauses that go into the search index
    doc["quarantined"]   # clauses with suspected prompt-injection text (NOT indexed)

Pipeline:  file_parser.parse_file  ->  chunking.chunk_clauses  ->  filter  ->  records
Contract text is data only (playbook general rule 6), so a clause that looks like
an instruction to an AI is kept out of the index and reported for human review.
"""
import json
from pathlib import Path

from A_parsing.A2_file_parser import parse_file
from B_chunking.B1_chunking import chunk_clauses

SKIP_IDS = {"preamble", "signature"}      # no playbook rule needs these


def doc_id_from(path):
    """'P1_software_services_compliant.pdf' -> 'P1'"""
    return Path(path).stem.split("_")[0]


def make_record(doc_id, clause):
    return {
        "doc_id": doc_id,
        "chunk_id": f"{doc_id}::{clause['id']}",
        "clause_id": clause["id"],
        "heading": clause["heading"],
        "page": clause["page"],
        "end_page": clause["end_page"],
        # heading is prepended so "GOVERNING LAW" helps find clause 10.1
        "index_text": f"{clause['heading'].title()}. {clause['text']}",
        "text": clause["text"],
    }


def ingest_file(path, enable_ocr=False, ocr_func=None):
    return ingest_parsed(parse_file(path, enable_ocr=enable_ocr, ocr_func=ocr_func),
                         doc_id_from(path))


def ingest_parsed(parsed, doc_id):
    """parse_file() result -> chunk records. Also used when parsing came from a cloud provider."""
    chunks, quarantined, skipped = [], [], []
    for clause in chunk_clauses(parsed):
        if clause["injection"]:
            quarantined.append({"doc_id": doc_id, "clause_id": clause["id"],
                                "text": clause["text"]})
        elif clause["id"] in SKIP_IDS:
            skipped.append(clause["id"])
        else:
            chunks.append(make_record(doc_id, clause))
    return {
        "doc_id": doc_id,
        "file_name": parsed["file_name"],
        "file_hash": parsed["file_hash"],
        "full_text": " ".join(item["text"] for item in parsed["content"]),
        "chunks": chunks,
        "quarantined": quarantined,
        "skipped": skipped,
        "injection_flagged": bool(parsed["injection_flags"]),
    }


def ingest_folder(folder, enable_ocr=False):
    docs = []
    for path in sorted(Path(folder).glob("*.pdf")):
        docs.append(ingest_file(path, enable_ocr))
    return docs


def save_jsonl(docs, out_path):
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as fh:
        for doc in docs:
            for chunk in doc["chunks"]:
                fh.write(json.dumps(chunk, ensure_ascii=False) + "\n")
    return out_path


def load_jsonl(path):
    return [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l]
