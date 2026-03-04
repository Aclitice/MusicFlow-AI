"""RAG engine for music theory knowledge retrieval.

Indexes JSON knowledge files into ChromaDB on startup,
then provides retrieval methods for the prompt engine.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

try:
    import chromadb  # type: ignore
except Exception:  # pragma: no cover
    chromadb = None

from app.config import settings

_client = None
_collection = None
_knowledge_cache: list[dict] = []

DATA_DIR = Path(__file__).parent / "data"


def _get_client():
    if chromadb is None:
        return None
    global _client
    if _client is None:
        persist_dir = os.path.join(settings.model_dir, "..", "chromadb")
        os.makedirs(persist_dir, exist_ok=True)
        _client = chromadb.PersistentClient(path=persist_dir)
    return _client


def _get_collection():
    if chromadb is None:
        return None
    global _collection
    if _collection is None:
        client = _get_client()
        if client is None:
            return None
        _collection = client.get_or_create_collection(
            name="music_knowledge",
            metadata={"hnsw:space": "cosine"},
        )
    return _collection


def index_knowledge():
    """Index all knowledge JSON files into ChromaDB. Safe to call multiple times."""
    global _knowledge_cache
    if _knowledge_cache:
        return

    documents = []
    metadatas = []
    ids = []

    for json_file in DATA_DIR.glob("*.json"):
        category = json_file.stem
        with open(json_file) as f:
            data = json.load(f)

        for i, item in enumerate(data):
            doc_id = f"{category}_{i}"
            doc_text = json.dumps(item, ensure_ascii=False)

            metadata = {"category": category}
            if isinstance(item, dict):
                if "genre" in item:
                    genre = item["genre"]
                    if isinstance(genre, list):
                        metadata["genre"] = ", ".join(genre)
                    else:
                        metadata["genre"] = genre
                if "mood" in item:
                    metadata["mood"] = item["mood"]

            documents.append(doc_text)
            metadatas.append(metadata)
            ids.append(doc_id)
            _knowledge_cache.append({"document": doc_text, "metadata": metadata, "id": doc_id})

    collection = _get_collection()
    if collection is not None and documents:
        collection.add(documents=documents, metadatas=metadatas, ids=ids)


def query_knowledge(
    query: str,
    n_results: int = 5,
    genre_filter: str | None = None,
    category_filter: str | None = None,
) -> list[str]:
    """Query the knowledge base and return relevant documents."""
    collection = _get_collection()
    if collection is None:
        return _fallback_query(query, n_results, genre_filter, category_filter)
    if collection.count() == 0:
        index_knowledge()

    where_filter = None
    if genre_filter and category_filter:
        where_filter = {
            "$and": [
                {"genre": {"$contains": genre_filter}},
                {"category": category_filter},
            ]
        }
    elif genre_filter:
        where_filter = {"genre": {"$contains": genre_filter}}
    elif category_filter:
        where_filter = {"category": category_filter}

    try:
        results = collection.query(
            query_texts=[query],
            n_results=n_results,
            where=where_filter,
        )
        return results["documents"][0] if results["documents"] else []
    except Exception:
        try:
            results = collection.query(query_texts=[query], n_results=n_results)
            return results["documents"][0] if results["documents"] else []
        except Exception:
            return _fallback_query(query, n_results, genre_filter, category_filter)


def query_knowledge_with_metadata(
    query: str,
    n_results: int = 5,
    genre_filter: str | None = None,
    category_filter: str | None = None,
) -> list[dict]:
    """Query knowledge and return document + metadata + distance."""
    collection = _get_collection()
    if collection is None:
        docs = _fallback_query_with_metadata(query, n_results, genre_filter, category_filter)
        return docs
    if collection.count() == 0:
        index_knowledge()

    where_filter = None
    if genre_filter and category_filter:
        where_filter = {
            "$and": [
                {"genre": {"$contains": genre_filter}},
                {"category": category_filter},
            ]
        }
    elif genre_filter:
        where_filter = {"genre": {"$contains": genre_filter}}
    elif category_filter:
        where_filter = {"category": category_filter}

    kwargs = {"query_texts": [query], "n_results": n_results}
    if where_filter:
        kwargs["where"] = where_filter

    try:
        results = collection.query(**kwargs)
    except Exception:
        try:
            results = collection.query(query_texts=[query], n_results=n_results)
        except Exception:
            return _fallback_query_with_metadata(query, n_results, genre_filter, category_filter)

    docs = results.get("documents", [[]])[0] if results.get("documents") else []
    metas = results.get("metadatas", [[]])[0] if results.get("metadatas") else []
    dists = results.get("distances", [[]])[0] if results.get("distances") else []
    out = []
    for i, doc in enumerate(docs):
        out.append(
            {
                "document": doc,
                "metadata": metas[i] if i < len(metas) else {},
                "distance": dists[i] if i < len(dists) else None,
            }
        )
    return out


def _fallback_query(
    query: str,
    n_results: int,
    genre_filter: str | None,
    category_filter: str | None,
) -> list[str]:
    return [
        d["document"]
        for d in _fallback_query_with_metadata(query, n_results, genre_filter, category_filter)
    ]


def _fallback_query_with_metadata(
    query: str,
    n_results: int,
    genre_filter: str | None,
    category_filter: str | None,
) -> list[dict]:
    if not _knowledge_cache:
        index_knowledge()
    q_tokens = {t for t in query.lower().split() if t}
    scored = []
    for item in _knowledge_cache:
        md = item.get("metadata", {})
        if genre_filter and genre_filter.lower() not in str(md.get("genre", "")).lower():
            continue
        if category_filter and category_filter != md.get("category"):
            continue
        text = item["document"].lower()
        overlap = sum(1 for t in q_tokens if t in text)
        scored.append((overlap, item))
    scored.sort(key=lambda x: x[0], reverse=True)
    out = []
    for overlap, item in scored[:n_results]:
        out.append(
            {
                "document": item["document"],
                "metadata": item.get("metadata", {}),
                "distance": None if overlap <= 0 else 1 / overlap,
            }
        )
    return out
