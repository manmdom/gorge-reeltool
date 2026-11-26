"""Freesound search with a strict CC0 / public-domain-zero gate."""
from .http import get_json

CC0_MARKERS = ("creativecommons.org/publicdomain/zero", "/publicdomain/zero/")


class Freesound:
    def __init__(self, api_key, min_duration=0.5, max_duration=30, page_size=15, licenses="cc0"):
        self.key = api_key
        self.min_duration = min_duration
        self.max_duration = max_duration
        self.page_size = page_size
        self.licenses = (licenses or "cc0").strip().lower()

    @staticmethod
    def is_cc0(license_url):
        url = (license_url or "").lower()
        return any(marker in url for marker in CC0_MARKERS) or url.endswith("/zero/")

    def search_cc0(self, query):
        if not self.key or self.licenses != "cc0":
            return []
        data = get_json(
            "https://freesound.org/apiv2/search/text/",
            headers={"Authorization": f"Token {self.key}"},
            params={
                "query": query,
                "page_size": self.page_size,
                "fields": "id,name,duration,license,previews,username,tags",
                "filter": f"duration:[{self.min_duration} TO {self.max_duration}]",
            },
        )
        return [item for item in data.get("results", []) if self.is_cc0(item.get("license"))]
