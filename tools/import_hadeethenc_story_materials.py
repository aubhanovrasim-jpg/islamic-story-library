#!/usr/bin/env python3
"""Import 1,000 source-verified Arabic/Russian HadeethEnc records for story research.

The imported records are source material, not 1,000 ready-made stories.
Translations are copied unchanged from HadeethEnc and must retain attribution.
"""
from __future__ import annotations

import json
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "library" / "hadeethenc_ru.jsonl"
BASE = "https://hadeethenc.com/api/v1"
DATASET_VERSION = "v2.25.0"
TARGET = 1000
PER_PAGE = 100
BATCH_SIZE = 40

# Companion and seerah categories come first. Broader virtues/ethics categories
# are included only to reach the requested research corpus size.
CATEGORY_PRIORITY = ["66", "101", "7", "67", "68", "5", "62", "80", "81", "6"]


def get_json(path: str, params: dict | None = None):
    query = urllib.parse.urlencode(params or {})
    url = f"{BASE}/{path.lstrip('/')}" + (f"?{query}" if query else "")
    request = urllib.request.Request(
        url, headers={"User-Agent": "islamic-story-library/1.0", "Accept": "application/json"}
    )
    last_error = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                return json.loads(response.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError) as exc:
            last_error = exc
            if attempt == 3:
                raise
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(str(last_error))


def rows_from(payload):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("data", "result", "hadeeths"):
            if isinstance(payload.get(key), list):
                return payload[key]
    return []


def collect_ids(category_titles):
    selected: dict[str, set[str]] = {}
    for category_id in CATEGORY_PRIORITY:
        page = 1
        while len(selected) < TARGET:
            payload = get_json("hadeeths/list/", {
                "language": "ru", "category_id": category_id,
                "page": page, "per_page": PER_PAGE
            })
            items = rows_from(payload)
            for item in items:
                translations = set(item.get("translations") or [])
                if "ru" not in translations or "ar" not in translations:
                    continue
                item_id = str(item.get("id", "")).strip()
                if item_id:
                    selected.setdefault(item_id, set()).add(category_id)
                    if len(selected) >= TARGET:
                        break
            meta = payload.get("meta", {}) if isinstance(payload, dict) else {}
            last_page = int(meta.get("last_page", page))
            if page >= last_page or not items:
                break
            page += 1
            time.sleep(0.12)
        if len(selected) >= TARGET:
            break

    if len(selected) < TARGET:
        raise RuntimeError(
            f"Only {len(selected)} Arabic/Russian records found in selected categories; "
            f"refusing to label a smaller corpus as {TARGET}."
        )
    return list(selected.items())[:TARGET]


def fetch_many(ids, language):
    result = {}
    for start in range(0, len(ids), BATCH_SIZE):
        batch = ids[start:start + BATCH_SIZE]
        payload = get_json("hadeeths/multiple/", {
            "ids": ",".join(batch), "language": language
        })
        for item in rows_from(payload):
            if isinstance(item, dict) and item.get("id") is not None:
                result[str(item["id"])] = item
        time.sleep(0.15)
    return result


def main():
    languages = get_json("languages")
    language_codes = {
        str(item.get("code")) for item in rows_from(languages)
        if isinstance(item, dict)
    }
    if not {"ru", "ar"}.issubset(language_codes):
        raise RuntimeError("HadeethEnc no longer reports both Arabic and Russian.")

    category_payload = get_json("categories/list/", {"language": "ru"})
    category_titles = {
        str(item.get("id")): str(item.get("title", ""))
        for item in rows_from(category_payload) if isinstance(item, dict)
    }
    ids_with_categories = collect_ids(category_titles)
    ids = [item_id for item_id, _ in ids_with_categories]
    arabic = fetch_many(ids, "ar")
    russian = fetch_many(ids, "ru")

    retrieved = []
    for item_id, category_ids in ids_with_categories:
        ar = arabic.get(item_id, {})
        ru = russian.get(item_id, {})
        ar_text = str(ar.get("hadeeth", "")).strip()
        ru_text = str(ru.get("hadeeth", "")).strip()
        if not ar_text or not ru_text:
            continue
        retrieved.append({
            "id": f"hadeethenc-{item_id}",
            "hadeethenc_id": item_id,
            "content_kind": "hadith_narration_source",
            "title_ar": str(ar.get("title", "")),
            "title_ru": str(ru.get("title", "")),
            "arabic_original": ar_text,
            "russian_translation": ru_text,
            "arabic_explanation": str(ar.get("explanation", "")),
            "russian_explanation": str(ru.get("explanation", "")),
            "russian_benefits": ru.get("benefits", []),
            "grade_ar": str(ar.get("grade", "")),
            "grade_ru": str(ru.get("grade", "")),
            "attribution": str(ru.get("attribution", "")),
            "reference": str(ru.get("reference", "")),
            "categories": [
                {"id": cid, "title_ru": category_titles.get(cid, "")}
                for cid in sorted(category_ids, key=lambda value: int(value))
            ],
            "publisher": "HadeethEnc.com",
            "source_url": f"https://hadeethenc.com/ru/browse/hadith/{item_id}",
            "api_endpoint": "https://hadeethenc.com/api/v1/hadeeths/multiple/",
            "dataset_version": DATASET_VERSION,
            "license_note": (
                "Russian translation copied unchanged from HadeethEnc. Preserve "
                "HadeethEnc.com attribution and dataset version; do not edit the translation."
            ),
            "editorial_status": "source_text_imported_requires_review",
            "publication_status": "test_only_not_for_auto_publication"
        })

    if len(retrieved) != TARGET:
        raise RuntimeError(
            f"Only {len(retrieved)} complete Arabic/Russian records retrieved; "
            f"expected exactly {TARGET}. No output was written."
        )

    OUT.write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in retrieved),
        encoding="utf-8"
    )
    companion_count = sum(
        1 for row in retrieved
        if any(cat["id"] in {"66", "101"} for cat in row["categories"])
    )
    print(
        f"Imported {len(retrieved)} Arabic/Russian source records; "
        f"{companion_count} are tagged in Companion categories. "
        f"Version: {DATASET_VERSION}. Output: {OUT.relative_to(ROOT)}"
    )


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        raise SystemExit(f"Import failed; no partial corpus was accepted: {exc}") from exc
