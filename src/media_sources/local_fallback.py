"""Scan local stock folders when online providers have no usable asset."""
from pathlib import Path

DEFAULT_FOLDERS = {
    "image": ["assets/stock/pixabay", "assets/stock/pexels"],
    "video": ["assets/stock/pixabay", "assets/stock/pexels", "assets/stock/mixkit", "assets/stock/videvo"],
    "audio": ["assets/sfx", "assets/stock/freesound", "assets/stock/mixkit", "assets/stock/videvo"],
}
EXTENSIONS = {
    "image": {".jpg", ".jpeg", ".png", ".webp"},
    "video": {".mp4", ".mov", ".webm", ".m4v"},
    "audio": {".wav", ".mp3", ".ogg", ".flac", ".m4a"},
}


def find_local(kind, folders=None):
    """Return file path strings (compatible with the original helper)."""
    found = []
    for folder in folders or DEFAULT_FOLDERS[kind]:
        path = Path(folder)
        if path.exists():
            found.extend(
                str(p) for p in path.rglob("*")
                if p.is_file() and p.suffix.lower() in EXTENSIONS[kind]
            )
    return found


def local_records(kind, folders=None):
    """Return pipeline-ready metadata records with an explicit local provider tag."""
    return [
        {"provider": "local", "kind": kind, "path": item, "url": item, "license": "local"}
        for item in find_local(kind, folders)
    ]
