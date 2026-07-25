"""
Website Scraper - scrapes documentation from a given URL.
Uses BeautifulSoup for HTML parsing.
"""

import os
import re
import hashlib
from urllib.parse import urljoin, urlparse
from typing import List, Dict
from bs4 import BeautifulSoup
import httpx

from app.chunking import chunk_text
from app.embeddings import generate_embeddings
from app.vector_store import add_documents


async def fetch_website_docs(url: str, max_pages: int = 10) -> Dict:
    """
    Scrape pages from a website, extract text, chunk, embed, and store.
    Returns summary of the scraping operation.
    """
    visited = set()
    to_visit = [url]
    all_chunks = []
    pages_scraped = 0
    domain = urlparse(url).netloc

    async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
        while to_visit and pages_scraped < max_pages:
            current_url = to_visit.pop(0)

            if current_url in visited:
                continue
            visited.add(current_url)

            try:
                response = await client.get(current_url)
                if response.status_code != 200:
                    continue
                content_type = response.headers.get("content-type", "")
                if "text/html" not in content_type:
                    continue
            except Exception:
                continue

            soup = BeautifulSoup(response.text, "html.parser")

            # Remove script and style elements
            for element in soup(["script", "style", "nav", "footer", "header"]):
                element.decompose()

            text = soup.get_text(separator="\n", strip=True)

            if len(text.strip()) < 50:
                continue

            pages_scraped += 1
            doc_name = f"web_{domain}_{_url_to_filename(current_url)}"

            chunks = chunk_text(
                text=text,
                chunk_size=500,
                chunk_overlap=50,
                document_name=doc_name,
                page_number=1,
            )
            all_chunks.extend(chunks)

            # Extract links for further crawling (same domain only)
            for link in soup.find_all("a", href=True):
                href = link["href"]
                full_url = urljoin(current_url, href)
                parsed = urlparse(full_url)
                # Only follow same-domain links, no fragments
                if parsed.netloc == domain and full_url not in visited:
                    clean_url = parsed._replace(fragment="").geturl()
                    if clean_url not in visited:
                        to_visit.append(clean_url)

    # Generate embeddings and store
    if all_chunks:
        texts = [c["text"] for c in all_chunks]
        metadatas = [c["metadata"] for c in all_chunks]
        embeddings_list = generate_embeddings(texts)
        ids = [
            f"web_{hashlib.md5(t.encode()).hexdigest()[:12]}_{i}"
            for i, t in enumerate(texts)
        ]
        add_documents(ids=ids, embeddings=embeddings_list, documents=texts, metadatas=metadatas)

    return {
        "pages_scraped": pages_scraped,
        "chunks_created": len(all_chunks),
    }


def _url_to_filename(url: str) -> str:
    """Convert a URL to a safe filename fragment."""
    parsed = urlparse(url)
    path = parsed.path.strip("/").replace("/", "_")
    if not path:
        path = "index"
    # Sanitize
    path = re.sub(r'[^\w\-.]', '_', path)
    return path[:80]
