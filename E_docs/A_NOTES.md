# Decisions to defend in the interview (Week 1)

* **Hybrid search (BM25 + vectors, merged with Reciprocal Rank Fusion).** Contract clauses hinge on exact
  words and numbers ("30 days", "gross negligence") where BM25 is strong, and on paraphrase where vectors help.
  RRF needs no score tuning because it merges ranks. Measured: see README table.
* **Embeddings.** Evaluation default is offline TF-IDF (no download, reproducible). For production, the first
  choice in `config/providers.json` is `nomic-embed-text` served by Ollama (offline, which the mentor prefers),
  then cloud embeddings, then local MiniLM. NOT yet benchmarked here: run `python eval/eval_retrieval.py --embedder st`
  on your machine and put the numbers next to the TF-IDF ones.
* **Reranking + retries.** Cheap and local: retrieval score + rule-specific wording check + word overlap.
  Each retry changes the query and widens k, because an identical call returns an identical answer.
* **Why not 10 agents.** Retrieval is deterministic code, not an agent. LLM agents start in Week 2 (extractor/verifier).
* **Token efficiency.** Only 10 chunks (one per rule) ever go to the LLM, never the full contract.
