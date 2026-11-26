#!/usr/bin/env python3
"""Discover optional stock media metadata for ReelTool scenes.

Reads a scenes/storyboard JSON file, writes an asset manifest, and never changes
the input scenes: Arabic narration, captions, timing and voice-over stay intact.

  python fetch_media.py --scenes scenes.json --out assets/media_manifest.json
"""
import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.media_sources import fetch_assets_for_scenes  # noqa: E402


def load_scenes(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, dict):
        raw = data.get("scenes") or data.get("shots") or []
    else:
        raw = data
    scenes = []
    for index, item in enumerate(raw):
        if not isinstance(item, dict):
            continue
        scene = dict(item)  # copy; never mutate the caller's scene object
        has_visual = any(k in scene for k in ("visualKeywords", "visual", "objects"))
        if not has_visual:
            scene["visualKeywords"] = scene.get("sub") or scene.get("line") or scene.get("image") or ""
        if "id" not in scene:
            scene["id"] = index
        scenes.append(scene)
    return scenes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenes", required=True, help="scenes.json or storyboard.json")
    parser.add_argument("--out", required=True, help="output manifest JSON path")
    parser.add_argument("--project-root", help="working directory for local stock folders")
    args = parser.parse_args()

    if args.project_root:
        os.chdir(args.project_root)
    scenes = load_scenes(args.scenes)
    manifest = fetch_assets_for_scenes(scenes)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    summary = {
        "scenes": len(manifest),
        "images": sum(1 for s in manifest if s.get("image")),
        "videos": sum(1 for s in manifest if s.get("video")),
        "audio": sum(len(s.get("audio") or []) for s in manifest),
    }
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
