# ReelTool — حزمة مُستخلصة ومُصلّحة

أُعيد بناء هذه الحزمة من الملفات المرفقة (`SKILL.md`, `README.md`, `audio_studio.py`, `get_asr.sh`, `scene_template.html`, `sync.py`, `tts_gen.py`, `install_fonts.sh`, `PDF_TEXT_EXTRACTION.txt`, `requirements.txt`, `package.json`).

## ما استُخدم فعلياً في GorgeReels

1. **الأصوات الليبية**: `ar-LY-OmarNeural` و`ar-LY-ImanNeural` أصبحا الافتراضيين في `src/config.ts`.
2. **توقيت الكلمات**: حدث `WordBoundary` من edge-tts يُكتب إلى `build/tts/words.json`، ثم يحوّله `src/pipeline.ts` إلى كابشن يُبرز الكلمة المنطوقة.
3. **الموسيقى والمؤثرات**: `scripts/audio_studio.py` يولّد BGM حسب المزاج مع SFX وريفيرب وستيريو. يستدعيه `ffmpeg-assemble/scripts/assemble.py` عند `BGM=auto`، مع بقاء `make_bgm.py` كـ fallback.
4. **قواعد البحث والسيناريو**: أُضيفت إلى `docs/skills.md` وبرومت `docs/prompts/faceless-video-studio.md`.
5. **مصادر الوسائط**: وحدة `src/media_sources/` تبحث في Pixabay ثم Pexels للصور/الفيديو، وFreesound للمؤثرات CC0 فقط، ثم المجلدات المحلية، ثم البديل البرمجي. تُستدعى عبر `scripts/fetch_media.py` أثناء مرحلة `assets` وتُحفظ بياناتها في `media_manifest.json` دون لمس النص العربي أو التوقيتات.

## ما بقي مرجعاً فقط

- `scene_template.html` و`references/`: تصميم حركة الخطوط والانتقالات الـ16. لا يُشغّل على Render free لأن Chromium يتجاوز ذاكرة الخطة؛ النسخة المنفّذة هي ASS/libass.
- `scripts/sync.py` و`get_asr.sh`: توقيت الكلمات عبر Whisper. أثقل من اللازم على الخطة المجانية، لذا استُبدل بـ WordBoundary من edge-tts.

## ملاحظة عن الاستخراج

بعض أسطر ملف `PDF_TEXT_EXTRACTION.txt` كانت مكسورة بسبب تحويل PDF إلى نص (مثل `pcm` داخل `with wave.open`، وتعبير regex في `norm()`، وطول سطر `${F(...)` في `studio_engine.js`). أُصلحت النسخ المبنية هنا； ملفات JS الأصلية غير المُصلَحة تُركت في `references/` للرجوع فقط ولا تُستدعى من التطبيق.
