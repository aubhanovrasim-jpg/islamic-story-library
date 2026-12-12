#!/usr/bin/env python3
import json, pathlib, sys
p = pathlib.Path(__file__).resolve().parents[1] / "library" / "stories.jsonl"
seen = set()
errors = []
count = 0
for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
    if not line.strip():
        continue
    count += 1
    try:
        x = json.loads(line)
    except Exception as e:
        errors.append(f"line {n}: invalid JSON: {e}")
        continue
    for k in ("id","title_ru","language","kind","summary_ru","primary_references","source_class","reliability","editorial_status","publication_status"):
        if not x.get(k):
            errors.append(f"line {n}: missing {k}")
    if x.get("id") in seen:
        errors.append(f"line {n}: duplicate id {x.get('id')}")
    seen.add(x.get("id"))
    if x.get("language") != "ru":
        errors.append(f"line {n}: expected Russian language")
    if not x.get("primary_references"):
        errors.append(f"line {n}: no primary references")
if errors:
    print("\n".join(errors))
    sys.exit(1)

# Validate the separately stored Arabic/Russian HadeethEnc source corpus.
hp = pathlib.Path(__file__).resolve().parents[1] / "library" / "hadeethenc_ru.jsonl"
hadeeth_seen = set()
hadeeth_count = 0
if not hp.exists():
    errors.append("HadeethEnc source file is missing")
else:
    for n, line in enumerate(hp.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        hadeeth_count += 1
        try:
            x = json.loads(line)
        except Exception as e:
            errors.append(f"HadeethEnc line {n}: invalid JSON: {e}")
            continue
        for k in ("id", "hadeethenc_id", "arabic_original", "russian_translation",
                  "publisher", "source_url", "dataset_version", "editorial_status",
                  "publication_status"):
            if not x.get(k):
                errors.append(f"HadeethEnc line {n}: missing {k}")
        if x.get("id") in hadeeth_seen:
            errors.append(f"HadeethEnc line {n}: duplicate id {x.get('id')}")
        hadeeth_seen.add(x.get("id"))
        if x.get("publication_status") != "test_only_not_for_auto_publication":
            errors.append(f"HadeethEnc line {n}: record is not publication-blocked")
    if hadeeth_count != 1000:
        errors.append(f"HadeethEnc expected exactly 1000 records, got {hadeeth_count}")

if errors:
    print("\n".join(errors))
    sys.exit(1)
op = pathlib.Path(__file__).resolve().parents[1] / "openiti" / "catalog.jsonl"
op_seen = set()
op_count = 0
for n, line in enumerate(op.read_text(encoding="utf-8").splitlines(), 1):
    if not line.strip():
        continue
    op_count += 1
    try:
        x = json.loads(line)
    except Exception as e:
        errors.append(f"OpenITI line {n}: invalid JSON: {e}")
        continue
    for k in ("id", "openiti_book_uri", "openiti_version_uri", "title_ar", "author_latin", "text_url", "license"):
        if not x.get(k):
            errors.append(f"OpenITI line {n}: missing {k}")
    if x.get("id") in op_seen:
        errors.append(f"OpenITI line {n}: duplicate id {x.get('id')}")
    op_seen.add(x.get("id"))
    if not x.get("text_url", "").startswith("https://raw.githubusercontent.com/OpenITI/"):
        errors.append(f"OpenITI line {n}: unexpected source URL")
if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"OK: {count} Russian story cards; {hadeeth_count} HadeethEnc source records; {op_count} OpenITI source records, unique IDs verified")


# Validate imported HadeethEnc source records and historical/Companion candidates.
for rel, min_count in (
    ("library/hadeethenc_ru.jsonl", 1000),
    ("library/historical_hadith_candidates_ru.jsonl", 300),
):
    path = pathlib.Path(__file__).resolve().parents[1] / rel
    imported_seen = set()
    imported_count = 0
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        imported_count += 1
        try:
            x = json.loads(line)
        except Exception as e:
            errors.append(f"{rel} line {n}: invalid JSON: {e}")
            continue
        for key in ("id", "hadeethenc_id", "arabic_original", "russian_translation", "publisher", "source_url", "dataset_version"):
            if not x.get(key):
                errors.append(f"{rel} line {n}: missing {key}")
        if x.get("id") in imported_seen:
            errors.append(f"{rel} line {n}: duplicate id {x.get('id')}")
        imported_seen.add(x.get("id"))
        if not x.get("arabic_original", "").strip() or not x.get("russian_translation", "").strip():
            errors.append(f"{rel} line {n}: missing Arabic original or Russian translation")
    if imported_count < min_count:
        errors.append(f"{rel}: expected at least {min_count} records, found {imported_count}")
    print(f"{rel}: {imported_count} records, {len(imported_seen)} unique IDs")
if errors:
    print("\\n".join(errors))
    sys.exit(1)
