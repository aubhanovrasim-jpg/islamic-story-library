#!/usr/bin/env python3
"""Import Arabic originals and Russian translations from the official HadeethEnc API.

Required:
  HADEETHENC_VERSION=<version shown in the official dataset/download metadata>

Optional:
  HADEETHENC_CATEGORY_IDS=7,80,66,81,735,101,67,106
  HADEETHENC_MAX_ITEMS=5000
  HADEETHENC_PER_PAGE=100

The API is public and includes Russian. Translation text must be stored unchanged,
with publisher/source/version attribution, and refreshed when HadeethEnc updates it.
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
OUT = ROOT / "library" / "hadeethenc_ru.jsonl"
BASE = "https://hadeethenc.com/api/v1"


def get_json(path: str, params: dict | None = None):
    query = urllib.parse.urlencode(params or {})
    url = f"{BASE}/{path.lstrip('/')}" + (f"?{query}" if query else "")
    req = urllib.request.Request(url, headers={"User-Agent": "islamic-story-library/1.0"})
    with urllib.request.urlopen(req, timeout=40) as response:
        return json.loads(response.read().decode("utf-8"))


def main():
    version = os.environ.get("HADEETHENC_VERSION", "").strip()
    if not version:
        raise SystemExit(
            "Set HADEETHENC_VERSION to the version stated in the official HadeethEnc download metadata. "
            "No content was copied."
        )

    language_data = get_json("languages")
    languages = {x.get("code") for x in language_data}
    if "ru" not in languages or "ar" not in languages:
        raise SystemExit("HadeethEnc API does not currently report both Arabic and Russian.")

    category_ids = [
        x.strip() for x in os.environ.get(
            "HADEETHENC_CATEGORY_IDS", "7,80,66,81,735,101,67,106"
        ).split(",") if x.strip()
    ]
    max_items = int(os.environ.get("HADEETHENC_MAX_ITEMS", "5000"))
    per_page = min(100, max(1, int(os.environ.get("HADEETHENC_PER_PAGE", "100"))))
    retrieved = datetime.now(timezone.utc).isoformat()

    ids = {}
    for category_id in category_ids:
        page = 1
        while True:
            payload = get_json("hadeeths/list/", {
                "language": "ru", "category_id": category_id,
                "page": page, "per_page": per_page
            })
            for item in payload.get("data", []):
                translations = item.get("translations", [])
                if "ru" in translations and "ar" in translations:
                    ids.setdefault(str(item["id"]), set()).add(category_id)
            meta = payload.get("meta", {})
            last_page = int(meta.get("last_page", page))
            if page >= last_page or len(ids) >= max_items:
                break
            page += 1
            time.sleep(0.12)
        if len(ids) >= max_items:
            break

    rows = []
    for hadeeth_id, category_membership in ids.items():
        ar = get_json("hadeeths/one/", {"id": hadeeth_id, "language": "ar"})
        ru = get_json("hadeeths/one/", {"id": hadeeth_id, "language": "ru"})
        if not ar.get("hadeeth") or not ru.get("hadeeth"):
            continue
        rows.append({
            "id": f"hadeethenc-{hadeeth_id}",
            "hadeethenc_id": hadeeth_id,
            "title_ar": ar.get("title", ""),
            "title_ru": ru.get("title", ""),
            "arabic_original": ar.get("hadeeth", ""),
            "russian_translation": ru.get("hadeeth", ""),
            "russian_explanation": ru.get("explanation", ""),
            "russian_hints": ru.get("hints", []),
            "grade_ar": ar.get("grade", ""),
            "attribution_ar": ar.get("attribution", ""),
            "reference_ar": ar.get("reference", ""),
            "arabic_explanation": ar.get("explanation", ""),
            "categories": sorted(category_membership, key=int),
            "available_languages": ru.get("translations", ar.get("translations", [])),
            "publisher": "HadeethEnc.com",
            "source_url": f"https://hadeethenc.com/ru/browse/hadith/{hadeeth_id}",
            "api_endpoint": "https://hadeethenc.com/api/v1/hadeeths/one/",
            "dataset_version": version,
            "retrieved_at_utc": retrieved,
            "license_note": "Russian translation copied unchanged. Preserve HadeethEnc.com attribution and dataset version; update when the source updates; no edits to translated text.",
            "editorial_status": "source_text_imported_requires_review",
            "publication_status": "test_only_not_for_auto_publication"
        })
        time.sleep(0.12)

    if not rows:
        raise SystemExit("No Arabic/Russian records were returned; output was not written.")
    rows.sort(key=lambda x: int(x["hadeethenc_id"]))
    OUT.write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
        encoding="utf-8"
    )
    print(f"Imported {len(rows)} hadith records into {OUT.relative_to(ROOT)}")
    print(f"Categories: {', '.join(category_ids)} | version: {version}")


if __name__ == "__main__":
    try:
        main()
    except urllib.error.URLError as exc:
        raise SystemExit(f"HadeethEnc request failed: {exc}") from exc
