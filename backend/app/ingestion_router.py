"""
Ingestion Router - handles document upload, approval, embedding generation,
website scraping, and analytics.
"""

import os
import json
import shutil
from urllib.parse import urlparse
from datetime import datetime, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel

from app.database import get_db, DocumentRecord, QueryLog
from app.models import (
    DocumentUploadResponse,
    DocumentApproveRequest,
    DocumentOut,
    WebsiteScrapeRequest,
    WebsiteScrapeResponse,
    GenerateEmbeddingsRequest,
    GenerateEmbeddingsResponse,
    AnalyticsResponse,
)
from app.folder_watcher import ingest_single_document
from app.website_scraper import fetch_website_docs
from app.vector_store import get_collection_count, delete_document_chunks, delete_document_chunks_by_prefix

router = APIRouter()

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
PENDING_DIR = os.path.join(DATA_DIR, "pending_docs")
UPLOADED_DIR = os.path.join(DATA_DIR, "uploaded_docs")

ALLOWED_EXTENSIONS = {".txt", ".pdf", ".docx", ".md", ".html"}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB


class PipelineDocumentDeleteRequest(BaseModel):
    relative_path: str
    filename: str
    document_id: int | None = None
    source_folder: str | None = None
    filepath: str | None = None


def _resolve_source_document_path(document_name: str) -> str | None:
    """Resolve document name to a file path across known local document folders."""
    if not document_name:
        return None

    safe_name = os.path.basename(document_name)
    search_dirs = [
        os.path.join(DATA_DIR, "company_docs"),
        os.path.join(DATA_DIR, "uploaded_docs"),
        os.path.join(DATA_DIR, "pending_docs"),
    ]

    for base_dir in search_dirs:
        if not os.path.isdir(base_dir):
            continue
        for root, _, files in os.walk(base_dir):
            for filename in files:
                if filename.lower() == safe_name.lower():
                    return os.path.join(root, filename)
    return None


def _safe_relative_to_data(abs_path: str) -> str:
    return os.path.relpath(abs_path, DATA_DIR).replace("\\", "/")


def _allowed_circulation_roots() -> List[str]:
    return [
        os.path.join(DATA_DIR, "company_docs"),
        os.path.join(DATA_DIR, "uploaded_docs"),
        os.path.join(DATA_DIR, "pending_docs"),
    ]


def _collect_pipeline_documents(db: Session) -> List[dict]:
    records = db.query(DocumentRecord).all()
    by_filepath = {r.filepath: r for r in records if r.filepath}
    by_filename = {r.filename.lower(): r for r in records if r.filename}

    docs = []
    for root in _allowed_circulation_roots():
        if not os.path.isdir(root):
            continue
        root_name = os.path.basename(root)
        for dirpath, _, filenames in os.walk(root):
            for filename in filenames:
                ext = os.path.splitext(filename)[1].lower()
                if ext not in ALLOWED_EXTENSIONS:
                    continue

                abs_path = os.path.join(dirpath, filename)
                rec = by_filepath.get(abs_path) or by_filename.get(filename.lower())

                docs.append({
                    "id": rec.id if rec else None,
                    "filename": filename,
                    "relative_path": _safe_relative_to_data(abs_path),
                    "source_folder": root_name,
                    "status": rec.status if rec else ("ingested" if root_name == "company_docs" else "untracked"),
                    "approved": rec.approved if rec else (root_name == "company_docs"),
                    "chunk_count": rec.chunk_count if rec else 0,
                    "size_bytes": os.path.getsize(abs_path),
                    "created_at": rec.created_at.isoformat() if rec and rec.created_at else None,
                    "filepath": abs_path,
                })

    # Add scraped website documents tracked in DB.
    website_records = db.query(DocumentRecord).filter(DocumentRecord.source == "website").all()
    for rec in website_records:
        docs.append({
            "id": rec.id,
            "filename": rec.filename,
            "relative_path": f"website::{rec.id}",
            "source_folder": "website",
            "status": rec.status,
            "approved": rec.approved,
            "chunk_count": rec.chunk_count,
            "size_bytes": 0,
            "created_at": rec.created_at.isoformat() if rec.created_at else None,
            "filepath": rec.filepath,
        })

    docs.sort(key=lambda d: (d["source_folder"], d["filename"].lower()))
    return docs


@router.post("/upload_document", response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Upload a document for ingestion (goes to pending approval)."""
    # Validate extension
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}",
        )

    # Read file content with size limit
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large. Maximum 50 MB.")

    os.makedirs(PENDING_DIR, exist_ok=True)

    # Save to pending directory
    safe_filename = os.path.basename(file.filename)
    filepath = os.path.join(PENDING_DIR, safe_filename)

    # Avoid overwriting; append a number if file exists
    counter = 1
    base, extension = os.path.splitext(safe_filename)
    while os.path.exists(filepath):
        safe_filename = f"{base}_{counter}{extension}"
        filepath = os.path.join(PENDING_DIR, safe_filename)
        counter += 1

    with open(filepath, "wb") as f:
        f.write(content)

    # Record in database
    doc_record = DocumentRecord(
        filename=safe_filename,
        filepath=filepath,
        source="upload",
        status="pending",
    )
    db.add(doc_record)
    db.commit()
    db.refresh(doc_record)

    return DocumentUploadResponse(
        message="Document uploaded and pending approval.",
        filename=safe_filename,
        status="pending",
    )


@router.post("/approve_document")
def approve_document(request: DocumentApproveRequest, db: Session = Depends(get_db)):
    """Approve a pending document and trigger ingestion."""
    doc = db.query(DocumentRecord).filter(DocumentRecord.id == request.document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    if doc.status not in ("pending",):
        raise HTTPException(status_code=400, detail=f"Document status is '{doc.status}', cannot approve.")

    # Move from pending to uploaded
    os.makedirs(UPLOADED_DIR, exist_ok=True)
    new_path = os.path.join(UPLOADED_DIR, doc.filename)
    if os.path.exists(doc.filepath):
        shutil.move(doc.filepath, new_path)

    # Ingest the document
    chunk_count = ingest_single_document(new_path, source="upload")

    doc.filepath = new_path
    doc.status = "ingested"
    doc.approved = True
    doc.ingested_at = datetime.now(timezone.utc)
    doc.chunk_count = chunk_count
    db.commit()

    return {"message": f"Document approved and ingested. {chunk_count} chunks created."}


@router.get("/documents", response_model=List[DocumentOut])
def list_documents(db: Session = Depends(get_db)):
    """List all document records."""
    docs = db.query(DocumentRecord).order_by(DocumentRecord.created_at.desc()).all()
    return docs


@router.get("/pipeline_documents")
def list_pipeline_documents(db: Session = Depends(get_db)):
    """List all local documents currently inside circulation folders."""
    return _collect_pipeline_documents(db)


@router.delete("/pipeline_documents")
def delete_pipeline_document(request: PipelineDocumentDeleteRequest, db: Session = Depends(get_db)):
    """Delete a pipeline document and clean up embeddings and extracted assets."""
    # Website entries are DB-backed and do not have local files.
    if (request.source_folder or "").lower() == "website" or request.relative_path.startswith("website::"):
        website_record = None
        if request.document_id:
            website_record = db.query(DocumentRecord).filter(DocumentRecord.id == request.document_id).first()
        if website_record is None and request.relative_path.startswith("website::"):
            try:
                rec_id = int(request.relative_path.split("::", 1)[1])
                website_record = db.query(DocumentRecord).filter(DocumentRecord.id == rec_id).first()
            except (ValueError, IndexError):
                website_record = None
        if website_record is None and request.filename:
            website_record = (
                db.query(DocumentRecord)
                .filter(DocumentRecord.source == "website", DocumentRecord.filename == request.filename)
                .first()
            )
        if website_record is None:
            raise HTTPException(status_code=404, detail="Website document record not found")

        domain = ""
        try:
            domain = urlparse(website_record.filepath or "").netloc
        except Exception:
            domain = ""

        deleted_chunks = 0
        if domain:
            deleted_chunks += delete_document_chunks_by_prefix(f"web_{domain}_")
        deleted_chunks += delete_document_chunks(website_record.filename)

        db.delete(website_record)
        db.commit()

        return {
            "message": "Website embeddings removed from pipeline",
            "filename": website_record.filename,
            "deleted_chunks": deleted_chunks,
            "deleted_images": 0,
            "removed_records": 1,
        }

    rel_path = request.relative_path.replace("\\", "/").lstrip("/")
    abs_path = os.path.abspath(os.path.join(DATA_DIR, rel_path))
    data_abs = os.path.abspath(DATA_DIR)

    if not abs_path.startswith(data_abs):
        raise HTTPException(status_code=400, detail="Invalid document path")
    if not os.path.exists(abs_path):
        raise HTTPException(status_code=404, detail="Document file not found")

    allowed = any(abs_path.startswith(os.path.abspath(root)) for root in _allowed_circulation_roots())
    if not allowed:
        raise HTTPException(status_code=400, detail="Path is not in circulation folders")

    filename = os.path.basename(request.filename or abs_path)
    basename = os.path.splitext(filename)[0]

    deleted_chunks = delete_document_chunks(filename)

    image_dir = os.path.join(DATA_DIR, "images")
    deleted_images = 0
    if os.path.isdir(image_dir):
        for image_name in os.listdir(image_dir):
            if image_name.startswith(f"{basename}_"):
                try:
                    os.remove(os.path.join(image_dir, image_name))
                    deleted_images += 1
                except OSError:
                    pass

    linked_records = (
        db.query(DocumentRecord)
        .filter((DocumentRecord.filepath == abs_path) | (DocumentRecord.filename == filename))
        .all()
    )
    removed_records = len(linked_records)
    for rec in linked_records:
        db.delete(rec)

    os.remove(abs_path)
    db.commit()

    return {
        "message": "Document removed from pipeline",
        "filename": filename,
        "deleted_chunks": deleted_chunks,
        "deleted_images": deleted_images,
        "removed_records": removed_records,
    }


@router.post("/fetch_website_docs", response_model=WebsiteScrapeResponse)
async def scrape_website(request: WebsiteScrapeRequest, db: Session = Depends(get_db)):
    """Scrape documentation from a website URL."""
    result = await fetch_website_docs(url=str(request.url), max_pages=request.max_pages)

    # Record the website scraping
    doc_record = DocumentRecord(
        filename=f"website_{request.url[:80]}",
        filepath=str(request.url),
        source="website",
        status="ingested",
        approved=True,
        ingested_at=datetime.now(timezone.utc),
        chunk_count=result["chunks_created"],
    )
    db.add(doc_record)
    db.commit()

    return WebsiteScrapeResponse(
        message=f"Successfully scraped {result['pages_scraped']} pages.",
        pages_scraped=result["pages_scraped"],
        chunks_created=result["chunks_created"],
    )


@router.post("/generate_embeddings", response_model=GenerateEmbeddingsResponse)
def generate_embeddings_endpoint(
    request: GenerateEmbeddingsRequest, db: Session = Depends(get_db)
):
    """Re-generate embeddings for documents in company_docs folder."""
    company_docs_dir = os.path.join(DATA_DIR, "company_docs")
    total_chunks = 0

    if request.filepath:
        # Process single file
        if os.path.exists(request.filepath):
            chunk_count = ingest_single_document(request.filepath, source="company_folder")
            total_chunks += chunk_count
    else:
        # Process all files in company_docs
        if os.path.exists(company_docs_dir):
            for filename in os.listdir(company_docs_dir):
                filepath = os.path.join(company_docs_dir, filename)
                if os.path.isfile(filepath):
                    ext = os.path.splitext(filename)[1].lower()
                    if ext in ALLOWED_EXTENSIONS:
                        chunk_count = ingest_single_document(filepath, source="company_folder")
                        total_chunks += chunk_count

    return GenerateEmbeddingsResponse(
        message=f"Embeddings generated. {total_chunks} chunks processed.",
        chunks_processed=total_chunks,
    )


@router.get("/analytics", response_model=AnalyticsResponse)
def get_analytics(db: Session = Depends(get_db)):
    """Get query analytics and system metrics."""
    # Total query count
    query_count = db.query(func.count(QueryLog.id)).scalar() or 0

    # Average response time
    avg_time = db.query(func.avg(QueryLog.response_time_ms)).scalar() or 0.0

    # Top queries (most frequent)
    top_queries_raw = (
        db.query(QueryLog.user_query, func.count(QueryLog.id).label("count"))
        .group_by(QueryLog.user_query)
        .order_by(func.count(QueryLog.id).desc())
        .limit(10)
        .all()
    )
    top_queries = [{"query": q[0], "count": q[1]} for q in top_queries_raw]

    # Top documents (most retrieved)
    all_logs = db.query(QueryLog.retrieved_documents).all()
    doc_counts = {}
    for log in all_logs:
        try:
            docs = json.loads(log[0])
            for doc in docs:
                doc_counts[doc] = doc_counts.get(doc, 0) + 1
        except (json.JSONDecodeError, TypeError):
            continue

    top_documents = sorted(
        [{"document": k, "count": v} for k, v in doc_counts.items()],
        key=lambda x: x["count"],
        reverse=True,
    )[:10]

    return AnalyticsResponse(
        query_count=query_count,
        top_queries=top_queries,
        top_documents=top_documents,
        average_response_time=round(avg_time, 2),
    )


@router.get("/vector_store_stats")
def vector_store_stats():
    """Get statistics about the vector store."""
    count = get_collection_count()
    return {"total_chunks": count}


@router.get("/open_source_document")
def open_source_document(document_name: str):
    """
    Open a local source document in-browser by document name.
    PDFs can be opened with #page=N on the frontend URL hash.
    """
    file_path = _resolve_source_document_path(document_name)
    if not file_path or not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Source document not found")

    ext = os.path.splitext(file_path)[1].lower()
    media_type = {
        ".pdf": "application/pdf",
        ".txt": "text/plain; charset=utf-8",
        ".md": "text/markdown; charset=utf-8",
        ".html": "text/html; charset=utf-8",
        ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    }.get(ext, "application/octet-stream")

    return FileResponse(
        path=file_path,
        media_type=media_type,
        headers={"Content-Disposition": "inline"},
    )
