"""
Text chunking utilities for splitting documents into smaller pieces.
"""

from typing import List, Dict
import re


def chunk_text(
    text: str,
    chunk_size: int = 500,
    chunk_overlap: int = 50,
    document_name: str = "unknown",
    page_number: int = 1,
    image_paths: List[str] = None,
) -> List[Dict]:
    """
    Split text into chunks of approximately `chunk_size` tokens (words).
    Returns a list of dicts with text, metadata.
    """
    if image_paths is None:
        image_paths = []

    # Split into sentences to avoid breaking mid-sentence
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())

    chunks = []
    current_chunk_words = []
    current_word_count = 0
    section_title = _extract_section_title(text)

    for sentence in sentences:
        words = sentence.split()
        word_count = len(words)

        if current_word_count + word_count > chunk_size and current_chunk_words:
            chunk_text_str = " ".join(current_chunk_words)
            chunks.append({
                "text": chunk_text_str,
                "metadata": {
                    "document_name": document_name,
                    "page_number": page_number,
                    "section_title": section_title or "",
                    "image_path": image_paths[0] if image_paths else "",
                },
            })
            # Keep overlap
            overlap_words = current_chunk_words[-chunk_overlap:] if chunk_overlap > 0 else []
            current_chunk_words = overlap_words
            current_word_count = len(overlap_words)

        current_chunk_words.extend(words)
        current_word_count += word_count

    # Final chunk
    if current_chunk_words:
        chunk_text_str = " ".join(current_chunk_words)
        chunks.append({
            "text": chunk_text_str,
            "metadata": {
                "document_name": document_name,
                "page_number": page_number,
                "section_title": section_title or "",
                "image_path": image_paths[0] if image_paths else "",
            },
        })

    return chunks


def _extract_section_title(text: str) -> str:
    """Try to extract the first heading or title-like line."""
    lines = text.strip().split("\n")
    for line in lines[:5]:
        cleaned = line.strip()
        if cleaned and len(cleaned) < 200:
            # Check for markdown-style headings
            if cleaned.startswith("#"):
                return cleaned.lstrip("#").strip()
            # Check for all-caps titles
            if cleaned.isupper() and len(cleaned.split()) < 15:
                return cleaned
            # Return first non-empty line as potential title
            return cleaned
    return ""
