#!/usr/bin/env python3
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
errors = []


def read_jsonl(path, label, required, expected_count=None, minimum_count=None,
               blocked_status=None):
    seen = set()
    count = 0
    if not path.exists():
        errors.append(f"{label}: file is missing")
        return count
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        count += 1
        try:
            item = json.loads(line)
        except Exception as exc:
            errors.append(f"{label} line {line_no}: invalid JSON: {exc}")
            continue
        for key in required:
            if not item.get(key):
                errors.append(f"{label} line {line_no}: missing {key}")
        item_id = item.get("id")
        if item_id in seen:
            errors.append(f"{label} line {line_no}: duplicate id {item_id}")
        seen.add(item_id)
        if blocked_status and item.get("publication_status") != blocked_status:
            errors.append(f"{label} line {line_no}: publication is not blocked")
        if "arabic_original" in item and not str(item.get("arabic_original", "")).strip():
            errors.append(f"{label} line {line_no}: empty Arabic original")
        if "russian_translation" in item and not str(item.get("russian_translation", "")).strip():
            errors.append(f"{label} line {line_no}: empty Russian translation")
    if expected_count is not None and count != expected_count:
        errors.append(f"{label}: expected exactly {expected_count} records, got {count}")
    if minimum_count is not None and count < minimum_count:
        errors.append(f"{label}: expected at least {minimum_count} records, got {count}")
    print(f"{label}: {count} records, {len(seen)} unique IDs")
    return count


story_count = read_jsonl(
    ROOT / "library" / "stories.jsonl",
    "Russian story cards",
    ("id", "title_ru", "language", "kind", "summary_ru", "primary_references",
     "source_class", "reliability", "editorial_status", "publication_status"),
)
# Every editorial story card must remain Russian and have at least one reference.
for line_no, line in enumerate((ROOT / "library" / "stories.jsonl").read_text(encoding="utf-8").splitlines(), 1):
    if not line.strip():
        continue
    try:
        item = json.loads(line)
    except Exception:
        continue
    if item.get("language") != "ru":
        errors.append(f"Russian story cards line {line_no}: expected language=ru")
    if not item.get("primary_references"):
        errors.append(f"Russian story cards line {line_no}: no primary references")

hadeeth_count = read_jsonl(
    ROOT / "library" / "hadeethenc_ru.jsonl",
    "HadeethEnc Arabic/Russian source records",
    ("id", "hadeethenc_id", "arabic_original", "russian_translation", "publisher",
     "source_url", "dataset_version", "editorial_status", "publication_status"),
    expected_count=1000,
    blocked_status="test_only_not_for_auto_publication",
)

historical_count = read_jsonl(
    ROOT / "library" / "historical_hadith_candidates_ru.jsonl",
    "Historical/Companion candidates",
    ("id", "hadeethenc_id", "arabic_original", "russian_translation", "publisher",
     "source_url", "dataset_version", "editorial_status", "publication_status"),
    minimum_count=300,
    blocked_status="blocked_not_for_auto_publication",
)

openiti_count = read_jsonl(
    ROOT / "openiti" / "catalog.jsonl",
    "OpenITI source records",
    ("id", "openiti_book_uri", "openiti_version_uri", "title_ar",
     "author_latin", "text_url", "license"),
)
for line_no, line in enumerate((ROOT / "openiti" / "catalog.jsonl").read_text(encoding="utf-8").splitlines(), 1):
    if not line.strip():
        continue
    try:
        item = json.loads(line)
    except Exception:
        continue
    if not str(item.get("text_url", "")).startswith("https://raw.githubusercontent.com/OpenITI/"):
        errors.append(f"OpenITI source records line {line_no}: unexpected source URL")

if errors:
    print("\\n".join(errors))
    sys.exit(1)

print(
    f"OK: {story_count} Russian story cards; {hadeeth_count} HadeethEnc records; "
    f"{historical_count} historical/Companion candidates; {openiti_count} OpenITI records."
)
