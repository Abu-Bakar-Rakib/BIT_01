"""Quran (alquran.cloud + Mishary Alafasy recitation) and Bible (bible-api.com). Exact text, never from model memory."""
from __future__ import annotations

import httpx
from .. import config

EDITIONS = "quran-uthmani,en.sahih,bn.bengali"


async def quran(surah: int, ayah_from: int = 1, ayah_to: int | None = None, recite: bool = True) -> dict:
    surah = int(surah)
    if not 1 <= surah <= 114:
        return {"error": "Surah must be 1–114"}
    async with httpx.AsyncClient(timeout=30) as c:
        r = await c.get(f"https://api.alquran.cloud/v1/surah/{surah}/editions/{EDITIONS}")
    if r.status_code != 200:
        return {"error": f"Quran API error {r.status_code}"}
    ar, en, bn = r.json()["data"]
    n = ar["numberOfAyahs"]
    a, b = max(1, int(ayah_from)), min(n, int(ayah_to or n))
    ayahs = [{"n": i + 1, "global": ar["ayahs"][i]["number"], "arabic": ar["ayahs"][i]["text"],
              "en": en["ayahs"][i]["text"], "bn": bn["ayahs"][i]["text"]} for i in range(a - 1, b)]
    ui = [{"kind": "quran", "payload": {"surah": surah, "name": ar["name"], "english": ar["englishName"],
                                        "meaning": ar["englishNameTranslation"], "ayahs": ayahs}}]
    if recite:
        ui.append({"kind": "play", "payload": {
            "label": f"Recitation · {ar['englishName']} {a}–{b} · {config.QURAN_RECITER}",
            "urls": [f"/audio/quran/{config.QURAN_RECITER}/{x['global']}.mp3" for x in ayahs]}})
    short = ayahs if len(ayahs) <= 12 else ayahs[:12]
    return {"surah": surah, "name": ar["englishName"], "meaning": ar["englishNameTranslation"],
            "revelation": ar["revelationType"], "total_ayahs": n, "range": [a, b],
            "ayahs_for_context": [{"n": x["n"], "en": x["en"]} for x in short],
            "note": "Arabic text + recitation are on screen. Do not re-type the Arabic.", "_ui": ui}


async def bible(reference: str, translation: str = "kjv") -> dict:
    async with httpx.AsyncClient(timeout=30) as c:
        r = await c.get(f"https://bible-api.com/{reference}", params={"translation": translation})
    if r.status_code != 200:
        return {"error": f"Bible API error {r.status_code}"}
    j = r.json()
    return {"reference": j.get("reference"), "text": j.get("text", "").strip(), "translation": j.get("translation_name"),
            "_ui": [{"kind": "scripture", "payload": {"title": j.get("reference"), "text": j.get("text", "").strip(),
                                                      "source": j.get("translation_name")}}]}
