"""Pexels image and video search (visual fallback after Pixabay)."""
from .http import get_json


class Pexels:
    def __init__(self, api_key):
        self.key = api_key

    def images(self, query, orientation="portrait", per_page=12):
        if not self.key:
            return []
        data = get_json(
            "https://api.pexels.com/v1/search",
            headers={"Authorization": self.key},
            params={"query": query, "orientation": orientation, "per_page": per_page},
        )
        return data.get("photos", [])

    def videos(self, query, orientation="portrait", per_page=12, min_width=720, min_height=1280):
        if not self.key:
            return []
        data = get_json(
            "https://api.pexels.com/videos/search",
            headers={"Authorization": self.key},
            params={"query": query, "orientation": orientation, "per_page": per_page},
        )
        videos = []
        for video in data.get("videos", []):
            suitable = [
                f for f in video.get("video_files", [])
                if f.get("width", 0) >= min_width and f.get("height", 0) >= min_height
            ]
            if suitable:
                video["_selected_file"] = sorted(
                    suitable, key=lambda f: f.get("width", 0) * f.get("height", 0)
                )[0]
                videos.append(video)
        return videos
