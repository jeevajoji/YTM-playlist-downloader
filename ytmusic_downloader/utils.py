import re
import os

def sanitize_filename(filename: str) -> str:
    """
    Remove invalid characters from file names.
    Example: "Song:Title?" -> "Song-Title"
    """
    return re.sub(r'[\\/*?:"<>|]', "-", filename).strip()

def ensure_directory(path: str):
    """Create directory if it doesn't exist."""
    os.makedirs(path, exist_ok=True)