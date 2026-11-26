---
name: reeltool-media-pipeline
description: Extend and operate ReelTool with Pixabay, Pexels and Freesound asset discovery, CC0 audio filtering, local media fallbacks, and Arabic-safe scene handling.
---

# ReelTool — Media Sources Upgrade

## Mission
Integrate free stock media discovery into the existing GorgeReels/ReelTool production workflow. During the `assets` stage, after the storyboard is finalized and before rendering, find scene-relevant visuals and sounds using Pixabay (primary visuals), Pexels (visual fallback), and Freesound (CC0 audio). If APIs fail or return no usable results, use local media folders and finally the existing procedural motion-graphics/audio generation.

## Non-negotiable language and timing rules
- Keep `narration`, `onScreen`, `vo`, `caption`, and all visible Arabic text exactly as authored.
- Never translate or overwrite scene content to create search queries.
- Build separate English-only query strings from sound and visual descriptors.
- Do not change scene duration, voice-over timing, word alignment, caption timing, or audio mix merely because a stock asset was found.
- Only accept CC0 / public-domain-zero Freesound assets when `FREESOUND_LICENSES=cc0`.
- Never hardcode API keys. Read them from `.env`/environment variables.
- Never package `.env`, API keys, downloaded media, or private project output in a distributable ZIP.

## Providers and priority
1. **Pixabay** — images via `https://pixabay.com/api/`; videos via `https://pixabay.com/api/videos/`. Safe search, portrait orientation, and minimum video dimensions are configurable.
2. **Pexels** — image/video fallback with `PEXELS_API_KEY`; portrait video preferred for Reels.
3. **Freesound** — search via `https://freesound.org/apiv2/search/text/`; concise English query, duration filter, then CC0 URL validation.
4. **Local fallback** — scan `assets/stock/pixabay`, `assets/stock/pexels`, `assets/stock/mixkit`, `assets/stock/videvo`, and `assets/sfx`.
5. **Procedural fallback** — retained GorgeReels Pillow backgrounds + ReelTool `audio_studio.py` BGM/SFX.

## Layout in this skill
- `src/media_sources/query_translator.py`: Arabic cue → English search term mapper (never touches script text).
- `src/media_sources/pixabay.py`, `pexels.py`, `freesound.py`: API connectors.
- `src/media_sources/local_fallback.py`: local folder scan.
- `src/media_sources/pipeline.py`: scene orchestration, returns metadata only.
- `src/media_sources/config.py`: environment configuration.
- `scripts/fetch_media.py`: CLI used by `src/pipeline.ts`; writes `media_manifest.json`.
- `tests/test_media_sources.py`: offline tests (`python3 -m unittest discover -s tests`).

## Integration already applied
`src/pipeline.ts` writes a derived `media_scenes.json` from the finalized script scenes, calls `scripts/fetch_media.py`, saves `assets/media_manifest.json`, and adds discovered assets to the project asset list. The original script/storyboard JSON is never rewritten. Set `MEDIA_DISCOVERY_ENABLED=0` to skip discovery entirely.

## Validation checklist
- [ ] No API keys in source code, ZIP, logs, or Git.
- [ ] Arabic `narration`, `onScreen`, `caption` and `vo` remain unchanged after asset discovery.
- [ ] All Freesound search queries are English-only.
- [ ] Freesound results pass CC0 license URL validation.
- [ ] Pixabay/Pexels portrait video dimensions meet configured minimums.
- [ ] Local Mixkit/Videvo folders are checked when online providers fail.
- [ ] Procedural graphics/audio remain available as final fallback.
- [ ] Existing voice-over timing and rendering tests still pass.

## Security note
Credentials previously pasted into chat or source documents should be treated as exposed. Revoke/rotate them at the provider dashboards and use new keys only in your local `.env`. This package intentionally contains placeholders only.
