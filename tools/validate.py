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
print(f"OK: {count} records, {len(seen)} unique IDs")
