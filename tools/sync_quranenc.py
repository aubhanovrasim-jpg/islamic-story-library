#!/usr/bin/env python3
"""Fetch exact Quran Arabic text and a selected Russian QuranEnc translation.

Usage:
  QURANENC_TRANSLATION_KEY=<key> python tools/sync_quranenc.py

If the key is omitted, the script prints available Russian translation keys.
QuranEnc translation text is copied unchanged and must retain source/version
metadata and all current QuranEnc republication conditions.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parents[1]
STORIES = ROOT / "library" / "stories.jsonl"
OUTPUT = ROOT / "library" / "quran_verses.jsonl"
BASE = "https://quranenc.com/api/v1"


def get_json(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "islamic-story-library/1.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def parse_ref(value: str):
    # Supports references like 2:30-39, 2:30–39, and a single ayah 2:30.
    value = value.strip().replace("–", "-").replace("—", "-")
    if ":" not in value:
        return None
    sura_text, ayah_text = value.split(":", 1)
    try:
        sura = int(sura_text.strip())
        if "-" in ayah_text:
            first, last = ayah_text.split("-", 1)
            start, end = int(first.strip()), int(last.strip())
        else:
            start = end = int(ayah_text.strip())
        if not (1 <= sura <= 114 and 1 <= start <= end):
            return None
        return sura, start, end
    except ValueError:
        return None


def main():
    if not STORIES.exists():
        raise SystemExit("Missing library/stories.jsonl")
    records = [json.loads(line) for line in STORIES.read_text(encoding="utf-8").splitlines() if line.strip()]
    refs = {}
    for record in records:
        if record.get("kind") != "quranic_narrative":
            continue
        for item in record.get("primary_references", []):
            if item.get("source") != "Quran":
                continue
            parsed = parse_ref(item.get("reference", ""))
            if not parsed:
                continue
            sura, start, end = parsed
            refs.setdefault(sura, set()).update(range(start, end + 1))

    if not refs:
        raise SystemExit("No Quran references found in the library.")

    listing = get_json(f"{BASE}/translations/list/ru/?localization=ru")
    translations = listing.get("translations", [])
    key = os.environ.get("QURANENC_TRANSLATION_KEY", "").strip()
    if not key:
        print("Available Russian translations (choose a key and rerun):")
        for item in translations:
            print("\t".join(str(item.get(k, "")) for k in ("key", "title", "version", "last_update")))
        raise SystemExit("Set QURANENC_TRANSLATION_KEY. No files were changed.")

    selected = next((x for x in translations if x.get("key") == key), None)
    if not selected:
        raise SystemExit(f"Translation key {key!r} is not in the current Russian catalogue.")

    retrieved = datetime.now(timezone.utc).isoformat()
    output_rows = []
    for sura in sorted(refs):
        payload = get_json(f"{BASE}/translation/sura/{urllib.parse.quote(key, safe='')}/{sura}")
        verses = payload.get("result", [])
        by_ayah = {int(v["aya"]): v for v in verses if str(v.get("aya", "")).isdigit()}
        for ayah in sorted(refs[sura]):
            verse = by_ayah.get(ayah)
            if not verse:
                raise SystemExit(f"QuranEnc response omitted {sura}:{ayah}; output not written.")
            output_rows.append({
                "reference": f"{sura}:{ayah}",
                "arabic_text": verse.get("arabic_text", ""),
                "russian_translation": verse.get("translation", ""),
                "footnotes": verse.get("footnotes", ""),
                "publisher": "QuranEnc.com",
                "translation_key": key,
                "translation_title": selected.get("title", ""),
                "translation_version": selected.get("version", ""),
                "translation_last_update": selected.get("last_update", ""),
                "retrieved_at_utc": retrieved,
                "source_url": f"https://quranenc.com/api/v1/translation/aya/{key}/{sura}/{ayah}",
                "reuse_note": "Preserve the translation unchanged; retain publisher, source, version and transcript metadata; check current QuranEnc terms before republication."
            })
        time.sleep(0.15)

    # Write only after every referenced verse has been fetched successfully.
    OUTPUT.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in output_rows), encoding="utf-8")
    print(f"Wrote {len(output_rows)} exact Quran verse records to {OUTPUT.relative_to(ROOT)}")
    print(f"Translation: {selected.get('title')} | key={key} | version={selected.get('version')}")


if __name__ == "__main__":
    try:
        main()
    except urllib.error.URLError as exc:
        raise SystemExit(f"QuranEnc request failed: {exc}") from exc
