"""Retrieval (Week 1, step 6): BM25 + vector + hybrid search over clause chunks.

    from retrieval import Retriever, TfidfEmbedder
    emb = TfidfEmbedder().fit([c["index_text"] for c in all_chunks])
    r = Retriever(chunks_of_one_contract, method="hybrid", embedder=emb)
    r.search("How many days to pay an invoice?", k=3)

method = "bm25"   keyword match (exact words, numbers)
         "vector" meaning match (cosine similarity of embeddings)
         "hybrid" both, merged with Reciprocal Rank Fusion (RRF)

Embedders: TfidfEmbedder works offline with scikit-learn (default).
SentenceTransformerEmbedder gives true semantic vectors (needs `pip install
sentence-transformers` and a one-time model download).
"""
import math
import re
from collections import Counter

import numpy as np

STOP = set("a an the of to in on for and or by is are be as at with that this it its "
           "shall may any each from under which".split())


def tokenize(text):
    return [w for w in re.findall(r"[a-z0-9]+(?:\.[0-9]+)?", text.lower()) if w not in STOP]


# ------------------------------------------------------------------- BM25
class BM25:
    """Okapi BM25. Score = sum over query words of IDF * saturated term frequency."""

    def __init__(self, docs, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.tokens = [tokenize(d) for d in docs]
        self.tf = [Counter(t) for t in self.tokens]
        self.len = np.array([len(t) for t in self.tokens], dtype=float)
        self.avg = self.len.mean() if len(self.len) else 0.0
        n = len(docs)
        df = Counter(w for t in self.tokens for w in set(t))
        self.idf = {w: math.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in df.items()}

    def scores(self, query):
        out = np.zeros(len(self.tokens))
        for w in set(tokenize(query)):
            if w not in self.idf:
                continue
            for i, tf in enumerate(self.tf):
                f = tf.get(w, 0)
                if f:
                    denom = f + self.k1 * (1 - self.b + self.b * self.len[i] / self.avg)
                    out[i] += self.idf[w] * f * (self.k1 + 1) / denom
        return out


# --------------------------------------------------------------- embedders
class TfidfEmbedder:
    """Sparse TF-IDF vectors (word 1-2 grams). Offline, no model download."""

    def __init__(self):
        from sklearn.feature_extraction.text import TfidfVectorizer
        self.vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True,
                                   stop_words="english")

    def fit(self, texts):
        self.vec.fit(texts)
        return self

    def encode(self, texts):
        return self.vec.transform(texts).toarray()      # rows are L2-normalised


class SentenceTransformerEmbedder:
    """Dense semantic vectors, e.g. 'all-MiniLM-L6-v2'. Needs internet once."""

    def __init__(self, model="sentence-transformers/all-MiniLM-L6-v2"):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer(model)

    def fit(self, texts):
        return self

    def encode(self, texts):
        return np.asarray(self.model.encode(list(texts), normalize_embeddings=True))


class ManagedEmbedder:
    """Embeddings through the failover pool (api_manager). Vectors from different models are NOT
    comparable, so `signature` records which provider made them and the Retriever rebuilds its
    index whenever the signature changes (after a failover)."""

    def __init__(self, manager, batch=64, job_id=None):
        self.manager, self.batch, self.job_id = manager, batch, job_id
        self.signature = None

    def fit(self, texts):
        return self

    def encode(self, texts, prefer=None):
        texts, out = list(texts), []
        for i in range(0, len(texts), self.batch):
            res = self.manager.call("embeddings", "embed", {"texts": texts[i:i + self.batch]},
                                    prefer=prefer, job_id=self.job_id)
            sig = f"{res.provider}:{res.data.get('model')}"
            if self.signature not in (None, sig) and out:        # provider changed mid-batch: restart
                return self.encode(texts, prefer=res.provider)
            self.signature = sig
            out += res.data["vectors"]
        arr = np.asarray(out, dtype=float)
        norms = np.linalg.norm(arr, axis=1, keepdims=True)
        return arr / np.where(norms == 0, 1, norms)


# --------------------------------------------------------------- retriever
def rrf(rankings, k=60):
    """Reciprocal Rank Fusion: score = sum 1/(k + rank). Rankings are index lists."""
    fused = Counter()
    for ranking in rankings:
        for rank, idx in enumerate(ranking, start=1):
            fused[idx] += 1.0 / (k + rank)
    return fused


class Retriever:
    def __init__(self, chunks, method="hybrid", embedder=None):
        assert method in ("bm25", "vector", "hybrid")
        self.chunks, self.method = chunks, method
        texts = [c["index_text"] for c in chunks]
        self.texts = texts
        self.bm25 = BM25(texts) if method in ("bm25", "hybrid") else None
        self.embedder = embedder or TfidfEmbedder().fit(texts)
        self.matrix, self.degraded, self.index_signature = None, False, None
        if method in ("vector", "hybrid"):
            self._build_matrix()

    def _build_matrix(self):
        """Embed all chunks. If every embedding provider is down, degrade to keyword search (BM25)."""
        try:
            self.matrix = self.embedder.encode(self.texts)
            self.index_signature = getattr(self.embedder, "signature", None)
            self.degraded = False
        except Exception as err:
            if type(err).__name__ != "NoProviderAvailable":
                raise
            self.matrix, self.degraded = None, True
            if self.bm25 is None:
                self.bm25 = BM25(self.texts)

    def _vector_scores(self, query):
        qv = self.embedder.encode([query])[0]
        sig = getattr(self.embedder, "signature", None)
        if sig != self.index_signature:                  # failover changed the embedding model
            self._build_matrix()
            qv = self.embedder.encode([query])[0]
        if self.matrix is None or self.matrix.shape[1] != len(qv):
            raise LookupError("embedding model mismatch")
        return self.matrix @ qv

    def search(self, query, k=5):
        if self.method != "bm25" and (self.degraded or self.matrix is None):
            try:
                self._build_matrix()                     # providers may be back
            except Exception:
                pass
        if self.degraded and self.method != "bm25":
            scores = self.bm25.scores(query)
        elif self.method == "bm25":
            scores = self.bm25.scores(query)
        elif self.method == "vector":
            scores = self._vector_scores(query)
        else:
            try:
                vec = self._vector_scores(query)
            except Exception as err:
                if type(err).__name__ != "NoProviderAvailable" and not isinstance(err, LookupError):
                    raise
                self.degraded = True
                vec = None
            rank_b = list(np.argsort(-self.bm25.scores(query)))
            rank_v = list(np.argsort(-vec)) if vec is not None else rank_b
            fused = rrf([rank_b, rank_v])
            scores = np.array([fused.get(i, 0.0) for i in range(len(self.chunks))])
        order = np.argsort(-scores, kind="stable")[:k]
        return [(self.chunks[i], float(scores[i])) for i in order]
