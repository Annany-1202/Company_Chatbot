"""
RAG Pipeline - Hybrid search (vector + BM25 keyword) with LLM generation.
"""

import json
import os
import shutil
import time
from typing import List, Dict, Tuple
from rank_bm25 import BM25Okapi

from app.embeddings import generate_single_embedding
from app.vector_store import query_vectors, get_collection
from app.llm_interface import query_llm
from app.models import SourceCitation


IMAGE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "images")
LEGACY_IMAGE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "data", "images")


def _resolve_image_reference(raw_image_path: str) -> str:
    """Return a client-safe image filename and migrate legacy files when possible."""
    if not raw_image_path:
        return ""

    image_name = os.path.basename(raw_image_path)
    if not image_name:
        return ""

    os.makedirs(IMAGE_DIR, exist_ok=True)
    served_path = os.path.join(IMAGE_DIR, image_name)

    if os.path.exists(served_path):
        return image_name

    # Backward-compatibility for previously ingested PDFs written to backend/data/data/images
    legacy_path = os.path.join(LEGACY_IMAGE_DIR, image_name)
    if os.path.exists(legacy_path):
        try:
            shutil.copy2(legacy_path, served_path)
            return image_name
        except OSError:
            return ""

    # Handle absolute/relative metadata paths that still point to an existing file.
    candidate_path = raw_image_path
    if not os.path.isabs(candidate_path):
        candidate_path = os.path.abspath(candidate_path)

    if os.path.exists(candidate_path):
        try:
            shutil.copy2(candidate_path, served_path)
            return image_name
        except OSError:
            return ""

    return ""


def _get_all_chunks() -> Tuple[List[str], List[Dict], List[str]]:
    """Retrieve all documents and metadata from ChromaDB for BM25 indexing."""
    collection = get_collection()
    count = collection.count()
    if count == 0:
        return [], [], []
    results = collection.get(include=["documents", "metadatas"])
    documents = results.get("documents", [])
    metadatas = results.get("metadatas", [])
    ids = results.get("ids", [])
    return documents, metadatas, ids


def _bm25_search(query: str, top_k: int = 5) -> List[Dict]:
    """Perform BM25 keyword search across all chunks."""
    documents, metadatas, ids = _get_all_chunks()
    if not documents:
        return []

    # Tokenize documents for BM25
    tokenized_docs = [str(doc or "").lower().split() for doc in documents]
    bm25 = BM25Okapi(tokenized_docs)

    tokenized_query = query.lower().split()
    scores = bm25.get_scores(tokenized_query)

    # Get top-k results
    scored_results = []
    for i, score in enumerate(scores):
        if score > 0:
            doc_text = documents[i] if i < len(documents) else ""
            if not isinstance(doc_text, str):
                doc_text = str(doc_text or "")
            scored_results.append({
                "id": ids[i],
                "text": doc_text,
                "metadata": (metadatas[i] if i < len(metadatas) else {}) or {},
                "score": float(score),
                "source": "bm25",
            })

    scored_results.sort(key=lambda x: x["score"], reverse=True)
    return scored_results[:top_k]


def _vector_search(query: str, top_k: int = 5) -> List[Dict]:
    """Perform vector similarity search using ChromaDB."""
    query_embedding = generate_single_embedding(query)
    results = query_vectors(query_embedding, n_results=top_k)

    if not results or not results.get("documents"):
        return []

    search_results = []
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]
    ids_list = results["ids"][0] if "ids" in results else [""] * len(documents)

    for i in range(len(documents)):
        doc_text = documents[i]
        if not isinstance(doc_text, str):
            doc_text = str(doc_text or "")
        # ChromaDB returns distances; convert to similarity score
        similarity = 1.0 - distances[i]  # cosine distance to similarity
        search_results.append({
            "id": ids_list[i],
            "text": doc_text,
            "metadata": (metadatas[i] if i < len(metadatas) else {}) or {},
            "score": float(similarity),
            "source": "vector",
        })

    return search_results


def hybrid_search(query: str, top_k: int = 5) -> List[Dict]:
    """
    Perform hybrid search combining vector similarity and BM25 keyword search.
    Merge, deduplicate, and re-rank results.
    """
    vector_results = _vector_search(query, top_k=top_k)
    bm25_results = _bm25_search(query, top_k=top_k)

    # Merge results, preferring higher combined scores
    seen_ids = {}
    for result in vector_results:
        rid = result["id"]
        seen_ids[rid] = {
            **result,
            "vector_score": result["score"],
            "bm25_score": 0.0,
        }

    for result in bm25_results:
        rid = result["id"]
        if rid in seen_ids:
            seen_ids[rid]["bm25_score"] = result["score"]
        else:
            seen_ids[rid] = {
                **result,
                "vector_score": 0.0,
                "bm25_score": result["score"],
            }

    # Combined scoring: weighted sum (vector search weighted higher)
    combined = []
    for rid, data in seen_ids.items():
        # Normalize BM25 scores to 0-1 range approximately
        bm25_norm = min(data["bm25_score"] / 10.0, 1.0) if data["bm25_score"] > 0 else 0.0
        combined_score = 0.7 * data["vector_score"] + 0.3 * bm25_norm
        data["combined_score"] = combined_score
        data["score"] = combined_score
        combined.append(data)

    combined.sort(key=lambda x: x["combined_score"], reverse=True)
    return combined[:top_k]


async def rag_query(query: str, conversation_history: str = "") -> Dict:
    """
    Full RAG pipeline: search, build context, generate answer.
    Returns dict with response, sources, image_paths, and timing info.
    """
    start_time = time.time()

    # Hybrid search
    search_results = hybrid_search(query, top_k=5)

    # Build context from retrieved chunks
    context_parts = []
    sources = []
    image_paths = []
    retrieved_doc_names = []
    retrieval_scores = []

    for i, result in enumerate(search_results):
        meta = result.get("metadata") or {}
        if not isinstance(meta, dict):
            meta = {}

        text_content = result.get("text")
        if not isinstance(text_content, str):
            text_content = str(text_content or "")

        doc_name = meta.get("document_name", "Unknown")
        page_num = meta.get("page_number", 0)
        section = meta.get("section_title", "")
        img_path = _resolve_image_reference(meta.get("image_path", ""))

        context_parts.append(
            f"[Source {i + 1}: {doc_name}, Page {page_num}]\n{text_content}"
        )

        sources.append(SourceCitation(
            document_name=doc_name,
            page_number=page_num,
            section_title=section,
            chunk_text=text_content[:300],
            score=round(result["score"], 4),
            image_path=img_path if img_path else None,
        ))

        if img_path:
            image_paths.append(img_path)

        retrieved_doc_names.append(doc_name)
        retrieval_scores.append(round(result["score"], 4))

    context = "\n\n".join(context_parts)

    # Build prompt
    system_prompt = (
        "You are an Enterprise AI Assistant that answers questions about company documents. "
        "Use ONLY the provided context to answer. If the context does not contain enough "
        "information, say so clearly. Always cite which source document(s) your answer comes from."
    )

    prompt = f"""Context from company documents:
{context}

{f"Previous conversation:{chr(10)}{conversation_history}{chr(10)}" if conversation_history else ""}
Question: {query}

Provide a detailed, accurate answer based on the context above. Cite the source documents."""

    # Generate response
    response = await query_llm(prompt, model="mistral", system_prompt=system_prompt)

    elapsed_ms = (time.time() - start_time) * 1000

    return {
        "response": response,
        "sources": sources,
        "image_paths": image_paths,
        "retrieved_documents": retrieved_doc_names,
        "retrieval_scores": retrieval_scores,
        "response_time_ms": round(elapsed_ms, 2),
    }
