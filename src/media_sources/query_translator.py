"""Offline Arabic cue mapper. Never translates scripts, captions or voice-over."""
import re

AR_TO_EN = {
    "مطر": "rain", "رعد": "thunder", "بحر": "ocean waves", "موج": "ocean waves",
    "رياح": "wind", "هواء": "wind ambience", "نار": "fire crackling",
    "خطوات": "footsteps", "باب": "door creak", "قلب": "heartbeat",
    "نبض": "heartbeat", "ضحك": "laughter", "تصفيق": "applause",
    "طيور": "birds chirping", "غابة": "forest ambience", "مدينة": "city ambience",
    "شارع": "street traffic", "سيارة": "car engine", "قطار": "train passing",
    "تنبيه": "notification ping", "إشعار": "notification ping", "نقرة": "mouse click",
    "كتابة": "keyboard typing", "انفجار": "cinematic explosion", "اصطدام": "cinematic impact",
    "انتقال": "whoosh transition", "سريع": "fast whoosh", "هادئ": "calm ambient",
    "حزين": "sad piano", "توتر": "suspense drone", "غامض": "mysterious drone",
    "فرح": "happy upbeat", "نجاح": "success chime", "موسيقى": "background music",
    "بيانو": "piano", "جيتار": "acoustic guitar", "معدن": "metal clang",
    "زجاج": "glass breaking", "ورق": "paper rustle", "خشب": "wood knock",
    "صباح": "morning birds", "ليل": "night ambience",
    # Visual cues used by GorgeReels generated storyboards.
    "خلفية": "background", "ضوئية": "light lines", "ضوء": "soft light",
    "دوائر": "circles", "شبكة": "network lines", "نقاط": "glowing dots",
    "فضول": "curiosity", "أفكار": "ideas",
}
WORD_RE = re.compile(r"[A-Za-z0-9]+")


def english_query(value, fallback="sound effect", max_words=6):
    """Map known Arabic cues and retain existing English terms; output is English-only."""
    if value is None:
        return fallback
    raw = str(value).strip()
    mapped = []
    for ar in sorted(AR_TO_EN, key=len, reverse=True):
        if ar in raw:
            mapped.append(AR_TO_EN[ar])
            raw = raw.replace(ar, " ")
    mapped.extend(WORD_RE.findall(raw.lower()))
    words, seen = [], set()
    for token in " ".join(mapped).lower().split():
        if token not in seen:
            seen.add(token)
            words.append(token)
        if len(words) >= max_words:
            break
    return " ".join(words) or fallback
