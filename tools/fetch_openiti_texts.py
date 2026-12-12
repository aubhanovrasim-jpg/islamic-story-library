#!/usr/bin/env python3
"""Download selected Arabic OpenITI source texts locally; do not auto-commit them."""
from __future__ import annotations
import argparse, json, pathlib, re, sys, time, urllib.error, urllib.request
ROOT=pathlib.Path(__file__).resolve().parents[1]
CATALOG=ROOT/"openiti"/"catalog.jsonl"
OUT=ROOT/"openiti"/"texts"
def safe_name(v): return re.sub(r"[^A-Za-z0-9._-]+","_",v)
def main():
 p=argparse.ArgumentParser()
 p.add_argument("--limit",type=int,default=50)
 p.add_argument("--ids",help="Comma-separated catalogue IDs")
 p.add_argument("--max-mb",type=int,default=20)
 p.add_argument("--pause",type=float,default=0.2)
 a=p.parse_args()
 rows=[json.loads(x) for x in CATALOG.read_text(encoding="utf-8").splitlines() if x.strip()]
 if a.ids:
  wanted={x.strip() for x in a.ids.split(",") if x.strip()}
  rows=[x for x in rows if x["id"] in wanted]
  missing=wanted-{x["id"] for x in rows}
  if missing: raise SystemExit("Unknown IDs: "+", ".join(sorted(missing)))
 else: rows=rows[:max(0,a.limit)]
 OUT.mkdir(parents=True,exist_ok=True)
 done=skip=fail=0; cap=max(1,a.max_mb)*1024*1024
 for x in rows:
  stem=safe_name(x["id"]+"__"+x["openiti_version_uri"])
  target=OUT/(stem+".txt"); side=OUT/(stem+".json")
  if target.exists() and side.exists(): skip+=1; continue
  req=urllib.request.Request(x["text_url"],headers={"User-Agent":"islamic-story-library/1.0"})
  try:
   with urllib.request.urlopen(req,timeout=60) as res:
    length=res.headers.get("Content-Length")
    if length and int(length)>cap:
     print("SKIP too large:",x["id"]); skip+=1; continue
    raw=res.read(cap+1)
   if len(raw)>cap: print("SKIP too large:",x["id"]); skip+=1; continue
   target.write_text(raw.decode("utf-8-sig",errors="replace"),encoding="utf-8")
   meta={k:x.get(k) for k in ("id","title_ar","title_latin","author_ar","author_latin","openiti_book_uri","openiti_version_uri","text_url","license","attribution","categories")}
   meta["content_language"]="Arabic"; meta["russian_translation_status"]="not_translated"; meta["downloaded_bytes"]=len(raw)
   side.write_text(json.dumps(meta,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
   done+=1; print("OK",x["id"],len(raw))
  except (urllib.error.URLError,TimeoutError,OSError,ValueError) as e:
   fail+=1; print("ERROR",x["id"],e,file=sys.stderr)
  time.sleep(max(0,a.pause))
 print(f"Finished: downloaded={done}, skipped={skip}, failed={fail}, selected={len(rows)}")
 return 1 if fail else 0
if __name__=="__main__": raise SystemExit(main())
