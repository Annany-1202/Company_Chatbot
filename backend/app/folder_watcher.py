"""
Folder Watcher - monitors the company_docs directory for new files
and triggers the ingestion pipeline automatically.
"""

import os
import time
import threading
import logging
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

from app.document_loader import load_document
from app.chunking import chunk_text
from app.embeddings import generate_embeddings
from app.vector_store import add_documents
import hashlib

logger = logging.getLogger(__name__)

WATCH_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "company_docs")

SUPPORTED_EXTENSIONS = {".txt", ".pdf", ".docx", ".md", ".html"}


class DocumentIngestionHandler(FileSystemEventHandler):
    """Handles new file events in the watched directory."""

    def on_created(self, event):
        if event.is_directory:
            return
        ext = os.path.splitext(event.src_path)[1].lower()
        if ext in SUPPORTED_EXTENSIONS:
            logger.info(f"New document detected: {event.src_path}")
            # Wait a moment for the file to be fully written
            time.sleep(1)
            try:
                ingest_single_document(event.src_path, source="company_folder")
                logger.info(f"Successfully ingested: {event.src_path}")
            except Exception as e:
                logger.error(f"Error ingesting {event.src_path}: {e}")


def ingest_single_document(filepath: str, source: str = "company_folder") -> int:
    """
    Ingest a single document: load, chunk, embed, store.
    Returns the number of chunks created.
    """
    filename = os.path.basename(filepath)
    pages = load_document(filepath)

    all_chunks = []
    for text, page_num, image_paths in pages:
        if not text.strip():
            continue
        chunks = chunk_text(
            text=text,
            chunk_size=500,
            chunk_overlap=50,
            document_name=filename,
            page_number=page_num,
            image_paths=image_paths,
        )
        all_chunks.extend(chunks)

    if not all_chunks:
        return 0

    texts = [c["text"] for c in all_chunks]
    metadatas = [c["metadata"] for c in all_chunks]
    embeddings_list = generate_embeddings(texts)

    ids = [
        f"{filename}_{hashlib.md5(t.encode()).hexdigest()[:12]}_{i}"
        for i, t in enumerate(texts)
    ]

    add_documents(ids=ids, embeddings=embeddings_list, documents=texts, metadatas=metadatas)

    return len(all_chunks)


_observer = None


def start_folder_watcher():
    """Start the folder watcher in a background thread."""
    global _observer
    if _observer is not None:
        return  # Already running

    os.makedirs(WATCH_DIR, exist_ok=True)

    event_handler = DocumentIngestionHandler()
    _observer = Observer()
    _observer.schedule(event_handler, WATCH_DIR, recursive=True)
    _observer.daemon = True
    _observer.start()
    logger.info(f"Folder watcher started on: {WATCH_DIR}")


def stop_folder_watcher():
    """Stop the folder watcher."""
    global _observer
    if _observer:
        _observer.stop()
        _observer.join(timeout=5)
        _observer = None
        logger.info("Folder watcher stopped.")
