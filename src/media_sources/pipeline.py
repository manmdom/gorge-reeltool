"""Scene-level asset discovery with provider and local fallbacks.

Returns metadata/paths only. The caller decides how to place assets on the timeline.
Arabic script, captions, voice-over and timing fields are never modified.
"""
from pathlib import Path

from .config import settings
from .query_translator import english_query
from .pixabay import Pixabay
from .pexels import Pexels
from .freesound import Freesound
from .local_fallback import local_records


def _first(items):
    return items[0] if items else None


def _pick_url(mapping, *keys):
    for key in keys:
        value = mapping.get(key)
        if value:
            return value
    return ""


def _image_record(item, provider):
    if provider == "pixabay":
        url = _pick_url(item, "webformatURL", "largeImageURL", "previewURL")
    else:
        url = _pick_url(item.get("src") or {}, "portrait", "medium", "large", "original")
    return {
        "provider": provider,
        "kind": "image",
        "id": item.get("id"),
        "url": url,
        "title": item.get("title") or item.get("alt") or "",
        "license": provider,
        "license_url": item.get("license_url") or item.get("license") or "",
    }


def _video_record(item, provider):
    variant = item.get("_selected_variant") or item.get("_selected_file") or {}
    return {
        "provider": provider,
        "kind": "video",
        "id": item.get("id"),
        "url": _pick_url(variant, "url", "link"),
        "title": item.get("title") or "",
        "width": variant.get("width"),
        "height": variant.get("height"),
        "duration": variant.get("duration") or item.get("duration"),
        "license": provider,
    }


def _audio_record(item):
    previews = item.get("previews") or {}
    return {
        "provider": "freesound",
        "kind": "audio",
        "id": item.get("id"),
        "name": item.get("name") or "",
        "username": item.get("username") or "",
        "duration": item.get("duration"),
        "license": "cc0",
        "license_url": item.get("license") or "",
        "url": _pick_url(previews, "preview-hq-mp3", "preview-hq-ogg", "preview-lq-mp3"),
    }


def _sound_texts(scene):
    texts = []
    for key in ("sfx", "freesoundCues", "freesoundAmbience", "mood", "transition"):
        value = scene.get(key)
        if isinstance(value, list):
            texts.extend(str(x) for x in value if x)
        elif value:
            texts.append(str(value))
    return texts


def fetch_scene_assets(scene, output_dir=None):
    """Discover optional visual/audio metadata for one scene; the scene is untouched."""
    out = Path(output_dir or settings.output_dir)
    out.mkdir(parents=True, exist_ok=True)

    visual_text = (
        scene.get("visualKeywords") or scene.get("visual") or scene.get("objects")
        or scene.get("title") or ""
    )
    visual_query = english_query(visual_text, fallback="cinematic background")
    audio_query = english_query(" ".join(_sound_texts(scene)), fallback="ambient sound")

    result = {
        "scene_id": scene.get("id"),
        "visual_query": visual_query,
        "audio_queries": [audio_query],
        "image": None,
        "video": None,
        "audio": [],
        "fallbacks": [],
    }
    if not getattr(settings, "enabled", True):
        result["fallbacks"].append("Media discovery disabled by MEDIA_DISCOVERY_ENABLED")
        return result

    pix = Pixabay(
        settings.pixabay_key, settings.safe_search,
        settings.min_video_width, settings.min_video_height,
    )
    pex = Pexels(settings.pexels_key)
    fs = Freesound(
        settings.freesound_key, settings.freesound_min_duration,
        settings.freesound_max_duration, settings.freesound_page_size,
        settings.freesound_licenses,
    )

    # Primary visual provider: Pixabay; fall back to Pexels when there is no usable hit.
    try:
        video_hits = pix.videos(visual_query)
        hit = _first(video_hits)
        if hit:
            result["video"] = _video_record(hit, "pixabay")
        else:
            image_hits = pix.images(visual_query, settings.image_orientation, settings.image_type)
            hit = _first(image_hits)
            if hit:
                result["image"] = _image_record(hit, "pixabay")
    except Exception as exc:  # network, quota, malformed payload
        result["fallbacks"].append(f"Pixabay: {exc}")

    if not result["video"] and not result["image"]:
        try:
            video_hits = pex.videos(
                visual_query, min_width=settings.min_video_width,
                min_height=settings.min_video_height,
            )
            hit = _first(video_hits)
            if hit:
                result["video"] = _video_record(hit, "pexels")
            else:
                image_hits = pex.images(visual_query, "portrait" if settings.prefer_vertical else "landscape")
                hit = _first(image_hits)
                if hit:
                    result["image"] = _image_record(hit, "pexels")
        except Exception as exc:
            result["fallbacks"].append(f"Pexels: {exc}")

    try:
        result["audio"] = [_audio_record(item) for item in fs.search_cc0(audio_query)]
    except Exception as exc:
        result["fallbacks"].append(f"Freesound: {exc}")

    if not result["video"] and not result["image"]:
        result["video"] = _first(local_records("video"))
        result["image"] = None if result["video"] else _first(local_records("image"))
        result["fallbacks"].append("Used local stock folders or generated motion graphics")
    if not result["audio"]:
        result["audio"] = local_records("audio")
        result["fallbacks"].append("Used local audio folders or procedural SFX")

    return result


def fetch_assets_for_scenes(scenes, output_dir=None):
    return [fetch_scene_assets(scene, output_dir=output_dir) for scene in scenes]
