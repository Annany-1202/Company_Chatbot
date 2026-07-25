"""
Image Handler - manages image extraction, storage, and serving.
"""

import os
import shutil
from typing import List, Optional

IMAGE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "images")


def ensure_image_dir():
    """Ensure the image directory exists."""
    os.makedirs(IMAGE_DIR, exist_ok=True)


def get_image_path(filename: str) -> Optional[str]:
    """Get the full path for an image by filename."""
    path = os.path.join(IMAGE_DIR, filename)
    if os.path.exists(path):
        return path
    return None


def list_images() -> List[str]:
    """List all images in the image directory."""
    ensure_image_dir()
    return [
        f for f in os.listdir(IMAGE_DIR)
        if f.lower().endswith((".png", ".jpg", ".jpeg", ".gif", ".bmp", ".svg", ".webp"))
    ]


def store_image(source_path: str, new_filename: Optional[str] = None) -> str:
    """Copy an image to the image directory. Returns the stored filename."""
    ensure_image_dir()
    if new_filename is None:
        new_filename = os.path.basename(source_path)
    dest = os.path.join(IMAGE_DIR, new_filename)
    shutil.copy2(source_path, dest)
    return new_filename


def get_image_url(filename: str) -> str:
    """Return the API URL to serve an image."""
    return f"/images/{filename}"
