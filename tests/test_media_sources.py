"""Offline tests for the media discovery layer (no network, no API keys)."""
import copy
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

SKILL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_ROOT))

from src.media_sources.config import settings  # noqa: E402
from src.media_sources.freesound import Freesound  # noqa: E402
from src.media_sources.local_fallback import local_records  # noqa: E402
from src.media_sources.pipeline import fetch_scene_assets  # noqa: E402
from src.media_sources.query_translator import english_query  # noqa: E402


class QueryTranslatorTest(unittest.TestCase):
    def test_arabic_query_is_english(self):
        self.assertEqual(english_query("مطر ورعد في الليل"), "rain thunder night ambience")
        self.assertEqual(english_query(None, fallback="ambient sound"), "ambient sound")

    def test_fallback_keeps_existing_english_terms(self):
        query = english_query("rain city lights", fallback="none")
        self.assertIn("rain", query)
        self.assertNotRegex(query, r"[؀-ۿ]")


class PipelineTest(unittest.TestCase):
    def test_scene_is_not_mutated(self):
        scene = {
            "id": 3,
            "script": "النص العربي كما هو",
            "caption": "عنوان",
            "vo": "تعليق صوتي",
            "dur": 5.2,
            "sfx": ["مطر"],
            "visualKeywords": "rainy street",
        }
        before = copy.deepcopy(scene)
        with tempfile.TemporaryDirectory() as tmp:
            offline = replace(
                settings, pixabay_key="", pexels_key="", freesound_key="",
                enabled=True, output_dir=Path(tmp),
            )
            with patch("src.media_sources.pipeline.settings", offline):
                result = fetch_scene_assets(scene, output_dir=tmp)
        self.assertEqual(scene, before)
        self.assertEqual(result["visual_query"], "rainy street")
        self.assertEqual(result["audio_queries"], ["rain"])

    def test_disabled_discovery_returns_empty_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            disabled = replace(settings, enabled=False, output_dir=Path(tmp))
            with patch("src.media_sources.pipeline.settings", disabled):
                result = fetch_scene_assets({"id": 1, "visual": "مدينة"}, output_dir=tmp)
        self.assertIsNone(result["image"])
        self.assertIsNone(result["video"])
        self.assertEqual(result["audio"], [])
        self.assertTrue(result["fallbacks"])


class LicenseAndFallbackTest(unittest.TestCase):
    def test_freesound_accepts_only_cc0(self):
        payload = {
            "results": [
                {"id": 1, "license": "http://creativecommons.org/publicdomain/zero/1.0/"},
                {"id": 2, "license": "http://creativecommons.org/licenses/by/4.0/"},
            ]
        }
        with patch("src.media_sources.freesound.get_json", return_value=payload):
            found = Freesound("token").search_cc0("rain")
        self.assertEqual([item["id"] for item in found], [1])

    def test_local_records_are_tagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "clip.mp4").write_bytes(b"")
            found = local_records("video", folders=[tmp])
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]["provider"], "local")
        self.assertEqual(found[0]["kind"], "video")


if __name__ == "__main__":
    unittest.main()
