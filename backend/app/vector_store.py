"""
Vector Store - ChromaDB integration for storing and querying document embeddings.
"""

import os
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional

CHROMA_DB_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "chroma_db")
COLLECTION_NAME = "enterprise_docs"

_client = None
_collection = None


def get_chroma_client():
    """Get or create a persistent ChromaDB client."""
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=CHROMA_DB_DIR)
    return _client


def get_collection():
    """Get or create the main document collection."""
    global _collection
    if _collection is None:
        client = get_chroma_client()
        _collection = client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )
    return _collection


def add_documents(
    ids: List[str],
    embeddings: List[List[float]],
    documents: List[str],
    metadatas: List[Dict],
):
    """Add documents with embeddings and metadata to ChromaDB."""
    collection = get_collection()
    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas,
    )


def query_vectors(
    query_embedding: List[float],
    n_results: int = 5,
    where: Optional[Dict] = None,
) -> Dict:
    """Query ChromaDB for similar documents."""
    collection = get_collection()
    params = {
        "query_embeddings": [query_embedding],
        "n_results": n_results,
        "include": ["documents", "metadatas", "distances"],
    }
    if where:
        params["where"] = where
    results = collection.query(**params)
    return results


def get_all_document_names() -> List[str]:
    """Get all unique document names in the collection."""
    collection = get_collection()
    all_meta = collection.get(include=["metadatas"])
    names = set()
    for meta in all_meta.get("metadatas", []):
        if meta and "document_name" in meta:
            names.add(meta["document_name"])
    return list(names)


def delete_document_chunks(document_name: str) -> int:
    """Delete all chunks belonging to a specific document and return count."""
    collection = get_collection()
    all_data = collection.get(include=["metadatas"])
    ids_to_delete = []
    for i, meta in enumerate(all_data.get("metadatas", [])):
        if meta and meta.get("document_name") == document_name:
            ids_to_delete.append(all_data["ids"][i])
    if ids_to_delete:
        collection.delete(ids=ids_to_delete)
    return len(ids_to_delete)


def delete_document_chunks_by_prefix(document_name_prefix: str) -> int:
    """Delete all chunks whose document_name starts with the given prefix."""
    collection = get_collection()
    all_data = collection.get(include=["metadatas"])
    ids_to_delete = []
    for i, meta in enumerate(all_data.get("metadatas", [])):
        doc_name = (meta or {}).get("document_name", "")
        if doc_name.startswith(document_name_prefix):
            ids_to_delete.append(all_data["ids"][i])
    if ids_to_delete:
        collection.delete(ids=ids_to_delete)
    return len(ids_to_delete)


def get_collection_count() -> int:
    """Get total number of chunks in the collection."""
    collection = get_collection()
    return collection.count()
