"""Pixabay image and video search (portrait-first for Reels)."""
from .http import get_json

BASE = "https://pixabay.com/api/"


class Pixabay:
    def __init__(self, api_key, safe_search=True, min_width=720, min_height=1280):
        self.key, self.safe_search = api_key, safe_search
        self.min_width, self.min_height = min_width, min_height

    def images(self, query, orientation="vertical", image_type="photo", category=None, per_page=12):
        if not self.key:
            return []
        params = {
            "key": self.key, "q": query, "image_type": image_type,
            "orientation": orientation, "safesearch": str(self.safe_search).lower(),
            "per_page": per_page, "order": "popular",
        }
        if category:
            params["category"] = category
        return get_json(BASE, params=params).get("hits", [])

    def videos(self, query, category=None, per_page=12):
        if not self.key:
            return []
        params = {
            "key": self.key, "q": query, "safesearch": str(self.safe_search).lower(),
            "per_page": per_page, "video_type": "film", "order": "popular",
        }
        if category:
            params["category"] = category
        hits = []
        for hit in get_json(BASE + "videos/", params=params).get("hits", []):
            variants = hit.get("videos", {})
            suitable = [
                v for v in variants.values()
                if v.get("width", 0) >= self.min_width and v.get("height", 0) >= self.min_height
            ]
            if suitable:
                hit["_selected_variant"] = sorted(
                    suitable, key=lambda v: v.get("width", 0) * v.get("height", 0)
                )[0]
                hits.append(hit)
        return hits
