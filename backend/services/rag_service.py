"""Retrieval-augmented-generation over the medical guideline documents in
datasets/medical_guidelines.

Deliberately dependency-free (no vector DB / embeddings library / torch):
this uses a classic TF-IDF vector-space model with cosine similarity
ranking, which is real, standard information-retrieval ML - just built on
stdlib `math`/`collections` instead of scikit-learn, so the project stays
runnable offline with zero heavyweight ML dependencies.

Why TF-IDF + cosine instead of raw keyword-overlap counting (the previous
approach): overlap counting treats every shared word equally, so a query
that happens to share a generic, corpus-wide word (e.g. "patient",
"symptom") with a document ranks that document the same as one sharing a
rare, highly diagnostic word (e.g. "anaphylaxis", "unresponsive"). TF-IDF
down-weights terms that appear in many documents (low IDF) and up-weights
terms that are frequent in a given document but rare across the corpus
(high TF-IDF), and cosine similarity normalizes for document length so a
long guideline doesn't win purely by containing more words. In a corpus
this small the effect is most visible on ties and near-ties, but the
mechanism is what a real retrieval system uses at any scale.
"""
import math
import os
import re
from collections import Counter
from functools import lru_cache

from utils.logger import get_logger

logger = get_logger(__name__)

_GUIDELINES_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "datasets", "medical_guidelines",
)

_STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "and", "or", "of", "to",
    "in", "on", "for", "with", "this", "that", "it", "as", "be", "by", "at",
    "patient", "patients",
}


def _tokenize(text: str) -> list:
    """Return the filtered token *list* (not a set) - duplicates matter for
    term-frequency weighting, unlike the old overlap-count approach."""
    words = re.findall(r"[a-z]+", text.lower())
    return [w for w in words if w not in _STOPWORDS and len(w) > 2]


@lru_cache(maxsize=1)
def _load_documents():
    docs = []
    if not os.path.isdir(_GUIDELINES_DIR):
        return docs
    for fname in sorted(os.listdir(_GUIDELINES_DIR)):
        if not fname.endswith(".txt"):
            continue
        path = os.path.join(_GUIDELINES_DIR, fname)
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read().strip()
        except OSError as e:
            logger.warning("Could not read guideline %s: %s", fname, e)
            continue
        if content:
            docs.append({"source": fname, "content": content, "tokens": _tokenize(content)})
    return docs


@lru_cache(maxsize=1)
def _build_tfidf_index():
    """Build TF-IDF vectors (as sparse dict {term: weight}) for every
    document in the corpus, each L2-normalized so a plain dot product with
    a similarly-normalized query vector gives cosine similarity directly.
    """
    docs = _load_documents()
    n_docs = len(docs)
    if n_docs == 0:
        return [], {}, []

    doc_freq = Counter()
    for doc in docs:
        for term in set(doc["tokens"]):
            doc_freq[term] += 1

    # Smoothed IDF (like scikit-learn's default): log((1+N)/(1+df)) + 1.
    # Keeps weights positive and avoids a divide-by-zero / log(0) for terms
    # that (in principle) appear in every document.
    idf = {term: math.log((1 + n_docs) / (1 + freq)) + 1.0 for term, freq in doc_freq.items()}

    vectors = []
    for doc in docs:
        tf = Counter(doc["tokens"])
        weights = {term: count * idf[term] for term, count in tf.items()}
        norm = math.sqrt(sum(w * w for w in weights.values())) or 1.0
        vectors.append({term: w / norm for term, w in weights.items()})

    return docs, idf, vectors


def search(query: str, top_k: int = 3) -> list:
    """Return up to top_k guideline snippets most relevant to the query,
    ranked by TF-IDF cosine similarity (highest first). Documents with zero
    similarity to the query are excluded."""
    docs, idf, doc_vectors = _build_tfidf_index()
    if not docs or not query.strip():
        return []

    query_tokens = _tokenize(query)
    if not query_tokens:
        return []

    q_tf = Counter(query_tokens)
    q_weights = {term: count * idf[term] for term, count in q_tf.items() if term in idf}
    if not q_weights:
        return []
    q_norm = math.sqrt(sum(w * w for w in q_weights.values())) or 1.0
    q_vector = {term: w / q_norm for term, w in q_weights.items()}

    scored = []
    for doc, vec in zip(docs, doc_vectors):
        # Cosine similarity = dot product of two L2-normalized vectors.
        score = sum(weight * vec.get(term, 0.0) for term, weight in q_vector.items())
        if score > 0:
            scored.append((score, doc))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    results = []
    for _, doc in scored[:top_k]:
        snippet = doc["content"]
        if len(snippet) > 400:
            snippet = snippet[:400].rsplit(" ", 1)[0] + "..."
        results.append(f"[{doc['source']}] {snippet}")
    return results


def reload_documents():
    """Clear the caches - call this if guideline files change at runtime."""
    _load_documents.cache_clear()
    _build_tfidf_index.cache_clear()
