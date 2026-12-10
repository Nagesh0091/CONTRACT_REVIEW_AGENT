"""Split parsed contract pages into numbered clauses.

    from A_parsing.A2_file_parser import parse_file
    from chunking import chunk_clauses
    clauses = chunk_clauses(parse_file("contract.pdf", enable_ocr=False))

Each clause is a dict:
    id        "6.1"  (or "preamble" / "signature")
    section   "6"
    heading   "CONFIDENTIALITY"
    page      page where the clause starts
    end_page  page where it ends
    text      the clause text, lines joined with single spaces
    injection True if the clause contains suspected prompt-injection text
"""
import re
import sys

from A_parsing.A2_file_parser import detect_injection

SECTION = re.compile(r"^(\d+)\.\s+([A-Z][A-Z0-9 ,&/\-]+)$")  # "6. CONFIDENTIALITY"
CLAUSE = re.compile(r"^(\d+\.\d+)\s+(.*)$")                    # "6.1 Each party..."
SIGNATURE = re.compile(r"^Signed for and on behalf of", re.I)
PAGE_FOOTER = re.compile(r"\bPage \d+ of \d+\s*$")             # "N1 - ... Page 1 of 3"


def _new(clause_id, section, heading, page):
    return {"id": clause_id, "section": section, "heading": heading,
            "page": page, "end_page": page, "lines": []}


def chunk_clauses(parsed):
    clauses = []
    current = _new("preamble", "0", "PREAMBLE", 1)
    section, heading = "0", "PREAMBLE"
    in_signature = False

    for item in parsed["content"]:
        m = re.match(r"Page (\d+)", item["location"])      # only PDFs have pages; Word/slides/images -> 1
        page = int(m.group(1)) if m else 1

        for raw in item["text"].splitlines():
            line = raw.strip()
            if not line or PAGE_FOOTER.search(line):
                continue

            if not in_signature and SIGNATURE.match(line):
                clauses.append(current)
                current = _new("signature", section, "SIGNATURES", page)
                current["lines"].append(line)
                in_signature = True
                continue

            if not in_signature:
                s = SECTION.match(line)
                if s:
                    section, heading = s.group(1), s.group(2).strip()
                    continue

                c = CLAUSE.match(line)
                if c:
                    clauses.append(current)
                    current = _new(c.group(1), section, heading, page)
                    current["lines"].append(c.group(2))
                    continue

            current["lines"].append(line)
            current["end_page"] = page

    clauses.append(current)

    result = []
    for c in clauses:
        text = " ".join(c.pop("lines")).strip()
        if not text:
            continue
        c["text"] = text
        c["injection"] = bool(detect_injection([{"location": c["id"], "text": text}]))
        result.append(c)
    return result


if __name__ == "__main__":
    from A_parsing.A2_file_parser import parse_file

    for clause in chunk_clauses(parse_file(sys.argv[1], enable_ocr=False)):
        flag = "  [INJECTION]" if clause["injection"] else ""
        print(f"{clause['id']:>9}  p{clause['page']}  {clause['heading'][:22]:22}  "
              f"{clause['text'][:60]}{flag}")