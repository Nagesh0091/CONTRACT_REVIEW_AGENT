# Contract Review Agent: Week 1 (+ API manager)

Checks a contract against a 10-rule playbook (R1-R10). Week 1 = rule book as JSON, 10 questions, parsing,
chunking, hybrid retrieval with self-check retries and reranking, 40 synthetic contracts, retrieval metrics.
On top of that: a provider-agnostic **API manager** (key rotation, failover, health, resumable jobs, admin dashboard)
and a hardened **upload filter** (only PDF, Word, PowerPoint, PNG/JPG).

## Layout (same folders as before; files renamed)

| Old name | New name | Role |
|---|---|---|
| `A_parse.py` | `src/file_parser.py` (+ `src/security.py`) | safe text extraction, 5 file families |
| `B_chunking.py` | `src/chunking.py` | clauses |
| `C_rulebook.py` | `src/rulebook.py` | rule book loader + deterministic rating |
| `D_ingest.py` | `src/ingest.py` | chunk records, injection quarantine |
| `E_retrieve.py` | `src/retrieval.py` | BM25, vector, hybrid (RRF), managed embeddings |
| `F_synthetic.py` | `src/synthetic_contracts.py` | 20 positive + 20 negative generator |
| new | `src/extraction.py` | **step 7**: one chunk per rule, validate, rerank, retry x3 |
| new | `src/pipeline.py` | resumable stages: validate, parse, chunk, extract |
| new | `src/api_manager/` | failover system (below) |
| new | `app/admin_dashboard.py` | Streamlit admin dashboard |
| new | `scripts/manage_keys.py`, `check_providers.py`, `run_pipeline.py` | CLI |

## Run

```bash
pip install -r requirements.txt            # + install Tesseract and LibreOffice on the machine
python scripts/run_week1.py                # rule book check, questions, 40 contracts, index, metrics, tests
python scripts/run_pipeline.py data/contracts/synthetic/S04_marketing.pdf --local
pytest
```
Put the mentor's 4 sample PDFs (P1, P2, N1, N2) in `data/contracts/pdf/`. Tests and checks that need them skip
themselves when they are absent.

## Week 1 checklist

| # | Task | Where |
|---|---|---|
| 1-3 | Rule book to JSON | `data/rulebook/rulebook.json`, `scripts/validate_rulebook.py` (51 boundary cases + 40 gold ratings) |
| 4 | 10 questions (one per rule) | `scripts/make_questions.py` -> `data/questions/questions.json` |
| 5-6 | Parse, chunk, retrieve | `file_parser`, `chunking`, `retrieval` |
| 7 | Self-check, retries, rerank | `src/extraction.py` |
| 8 | 20 positive + 20 negative contracts | `scripts/make_synthetic.py` (label is in `eval/synthetic_gold.json`) |
| 9 | Ground truth chunk per rule | gold `clause_id` per rule |
| 10-11 | Recall@k, Precision@k, MRR | `eval/eval_retrieval.py` -> `reports/retrieval_results.json` |
| 12-13 | Choices to justify | `docs/NOTES.md` |

Measured on 375 (contract, rule) cases from 40 synthetic contracts (TF-IDF embedder):

| query / method | R@1 | R@3 | P@1 | P@3 | MRR |
|---|---|---|---|---|---|
| question / bm25 | 0.957 | 1.000 | 0.957 | 0.333 | 0.979 |
| question / vector | 0.883 | 1.000 | 0.883 | 0.333 | 0.933 |
| question / hybrid | 0.955 | 1.000 | 0.955 | 0.333 | 0.972 |
| keyword / hybrid | 0.997 | 1.000 | 0.997 | 0.333 | 0.998 |

Self-check extractor: 100% final accuracy, 25/25 absent clauses reported "not_found".
**Read these numbers honestly:** the synthetic contracts come from one template and have only about 24 clauses each,
so Recall@3 = 1.0 is easy, and P@k is capped at 1/k (one gold clause per case). The retry path almost never fires on this
data (0%); it is proven by unit tests with a deliberately weak retriever. Expect lower scores on real contracts.
Next step for the metrics: add the 4 real samples and a few messy contracts the mentor writes.

## API manager (`src/api_manager/`)

Four pools, each with its own provider list: **llm**, **embeddings**, **ocr**, **document**.

| Your requirement | How it is done |
|---|---|
| 1 Check providers/keys | `validate_all()` at start-up and from the dashboard; a failed check opens the circuit at once |
| 2 Rotate keys | per call: least-recently-used usable key; auth error = key parked as invalid, quota = parked until reset, 429 = cooldown (Retry-After honoured) |
| 3 Switch provider | next provider by `priority` on timeout, 5xx, rate limit, no usable key |
| 4 Monitor | latency (moving average), calls, tokens, errors, provider-reported remaining quota, local `rpm`/`rpd`/`tpd` limits |
| 5 Retry with backoff | timeouts/5xx: up to `max_retries` with exponential backoff + jitter, then fail over |
| 6 Restore | circuit breaker (cool-down doubles up to 15 min) + background probe thread; parked keys re-checked after cool-down |
| 7 Separate pools | `pools` in `config/providers.json` |
| 8 Secure keys | env vars or Fernet-encrypted vault in SQLite; only fingerprint + last 4 chars are ever shown; secrets scrubbed from logs/events/errors |
| 9 Resume jobs | every stage output is saved; an outage parks the job (`waiting_for_provider`) and `resume_waiting()` continues from the last finished stage, even after a restart |
| 10 Dashboard | `streamlit run app/admin_dashboard.py` |

Details that matter:
* Embeddings from different models are not comparable. `ManagedEmbedder` records which model made the index; after a failover
  the index is rebuilt with the new model. If every embedding provider is down, retrieval degrades to BM25 instead of stopping.
* The last entry in each pool should be a **keyless local provider** (Ollama, Tesseract, local parser). That is what makes
  "keep working while any provider is available" true even when every cloud key is exhausted.
* Add a provider: write one class with `@register_provider("name")` (see `providers/base.py`), then add `"type": "name"`
  to the config. Replace one: change `type`/`options`. Any HTTP upload service: use `generic_http` with no code.

### Setting up keys

1. `cp config/providers.example.json config/providers.json` and keep the providers you want. Change model names to current ones
   (they change often; the ones in the example are placeholders to verify).
2. Give keys either way (never put them in the JSON, never commit them):
   * env: copy `.env.example` to `.env`, e.g. `GROQ_API_KEYS=key1,key2` (several keys = rotation), or
   * vault: `python scripts/manage_keys.py init`, then `python scripts/manage_keys.py add groq` (hidden prompt),
     or use the dashboard's Admin tab. Back up `.secrets/master.key`; without it stored keys cannot be decrypted.
3. `python scripts/check_providers.py`, then `export API_MANAGER_ADMIN_PASSWORD=... && streamlit run app/admin_dashboard.py --server.address 127.0.0.1`.

Free tiers are fine as extra capacity, but do not make them the only entry in a pool: set `limits` per key so the manager
spills to the next provider before a quota error happens.

## Security

* Allowed uploads: **.pdf, .doc, .docx, .ppt, .pptx, .png, .jpg/.jpeg** (5 families). Removed: txt, md, csv, xlsx, xls, html, json, xml, rtf, tiff, bmp, webp
  (fewer parsers = less attack surface; their libraries are no longer needed).
* Checked before any parser opens a file: extension allow-list, magic bytes, 20 MB limit, zip-bomb and path-traversal checks,
  no macros or embedded objects, no remote resources in Office files, no JavaScript/launch actions in PDFs, image pixel limit, safe file names.
* DOC/PPT are converted by LibreOffice in a throw-away profile with a timeout; the converted file is checked again.
* Prompt-injection text is quarantined from the index (unchanged heuristic: it flags, it does not guarantee).
* Admin dashboard needs a password, never shows keys. Run it on localhost or behind TLS/VPN.

## Known limits (please read)

* `data/rulebook/rulebook.json` was **rebuilt from your code and tests** (thresholds, if_missing rules, boundary cases; the 8 general
  rules and question wording are my own). It reproduces all 40 gold ratings. If you still have your original, keep yours and run `validate_rulebook.py`.
* The mentor's 4 PDFs are not included; `eval/gold_labels.json` is yours, unchanged.
* The provider classes were tested against stubbed HTTP only. I had no real keys or network, so run `check_providers.py` with real keys once.
* Images/OCR: the kickoff notes list OCR and images as out of scope; they are kept here because you asked for photo support. Drop them from `security.ALLOWED_EXTENSIONS` if the mentor objects.
* Only the embeddings and document/OCR pools are used by Week 1. The LLM pool is built and tested, ready for Week 2.
