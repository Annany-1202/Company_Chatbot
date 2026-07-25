"""
Document Loader - Handles extracting text from various document formats.
Supports: .txt, .pdf, .docx, .md, .html
"""

import os
from typing import List, Tuple

from app.image_handler import IMAGE_DIR, ensure_image_dir


def load_document(filepath: str) -> List[Tuple[str, int, List[str]]]:
    """
    Load a document and return a list of (text, page_number, image_paths) tuples.
    Each tuple represents a page or section.
    """
    ext = os.path.splitext(filepath)[1].lower()

    if ext == ".txt":
        return _load_txt(filepath)
    elif ext == ".md":
        return _load_txt(filepath)
    elif ext == ".pdf":
        return _load_pdf(filepath)
    elif ext == ".docx":
        return _load_docx(filepath)
    elif ext == ".html":
        return _load_html(filepath)
    else:
        # Try to read as plain text
        return _load_txt(filepath)


def _load_txt(filepath: str) -> List[Tuple[str, int, List[str]]]:
    """Load a plain text file."""
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()
    return [(content, 1, [])]


def _load_pdf(filepath: str) -> List[Tuple[str, int, List[str]]]:
    """Load a PDF file using PyMuPDF (fitz)."""
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(filepath)
        pages = []
        ensure_image_dir()
        image_dir = IMAGE_DIR

        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text()
            image_paths = []

            # Extract images from the page
            images = page.get_images(full=True)
            for img_idx, img in enumerate(images):
                xref = img[0]
                base_image = doc.extract_image(xref)
                image_bytes = base_image["image"]
                image_ext = base_image["ext"]
                img_filename = f"{os.path.splitext(os.path.basename(filepath))[0]}_p{page_num + 1}_img{img_idx + 1}.{image_ext}"
                img_path = os.path.join(image_dir, img_filename)
                with open(img_path, "wb") as img_file:
                    img_file.write(image_bytes)
                image_paths.append(img_filename)

            pages.append((text, page_num + 1, image_paths))

        doc.close()
        return pages
    except ImportError:
        # Fallback: return empty if PyMuPDF not installed
        return [("(PDF support requires PyMuPDF: pip install PyMuPDF)", 1, [])]


def _load_docx(filepath: str) -> List[Tuple[str, int, List[str]]]:
    """Load a DOCX file."""
    try:
        from docx import Document

        doc = Document(filepath)
        text = "\n".join([para.text for para in doc.paragraphs])
        return [(text, 1, [])]
    except ImportError:
        return [("(DOCX support requires python-docx: pip install python-docx)", 1, [])]


def _load_html(filepath: str) -> List[Tuple[str, int, List[str]]]:
    """Load an HTML file and extract text."""
    from bs4 import BeautifulSoup

    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        soup = BeautifulSoup(f.read(), "html.parser")
    text = soup.get_text(separator="\n", strip=True)
    return [(text, 1, [])]
