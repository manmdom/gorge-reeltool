"""Environment-driven configuration. No credentials are stored in source."""
from dataclasses import dataclass, field
from pathlib import Path
import os

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass


def _env(name: str, default: str = "") -> str:
    return os.getenv(name, default)


def _bool(name: str, default: str) -> bool:
    return _env(name, default).strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    pixabay_key: str = field(default_factory=lambda: _env("PIXABAY_API_KEY"))
    pexels_key: str = field(default_factory=lambda: _env("PEXELS_API_KEY"))
    freesound_key: str = field(default_factory=lambda: _env("FREESOUND_API_KEY"))
    freesound_client_id: str = field(default_factory=lambda: _env("FREESOUND_CLIENT_ID"))
    output_dir: Path = field(default_factory=lambda: Path(_env("MEDIA_OUTPUT_DIR", "assets/media")))
    cache_dir: Path = field(default_factory=lambda: Path(_env("MEDIA_CACHE_DIR", "assets/media_cache")))
    prefer_vertical: bool = field(default_factory=lambda: _bool("MEDIA_PREFER_VERTICAL", "true"))
    min_video_width: int = field(default_factory=lambda: int(_env("MEDIA_MIN_VIDEO_WIDTH", "720")))
    min_video_height: int = field(default_factory=lambda: int(_env("MEDIA_MIN_VIDEO_HEIGHT", "1280")))
    image_orientation: str = field(default_factory=lambda: _env("MEDIA_IMAGE_ORIENTATION", "vertical"))
    image_type: str = field(default_factory=lambda: _env("MEDIA_IMAGE_TYPE", "photo"))
    safe_search: bool = field(default_factory=lambda: _bool("MEDIA_SAFE_SEARCH", "true"))
    freesound_licenses: str = field(default_factory=lambda: _env("FREESOUND_LICENSES", "cc0").strip().lower())
    freesound_min_duration: float = field(default_factory=lambda: float(_env("FREESOUND_MIN_DURATION", "0.5")))
    freesound_max_duration: float = field(default_factory=lambda: float(_env("FREESOUND_MAX_DURATION", "30")))
    freesound_page_size: int = field(default_factory=lambda: int(_env("FREESOUND_PAGE_SIZE", "15")))
    enabled: bool = field(default_factory=lambda: _bool("MEDIA_DISCOVERY_ENABLED", "true"))


settings = Settings()
