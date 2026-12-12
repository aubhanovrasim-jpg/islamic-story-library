# Downloading OpenITI originals

The catalogue contains 1,200 unique work records. Full Arabic texts remain hosted by OpenITI; this repository stores exact source links rather than duplicating hundreds of megabytes.

```bash
python tools/fetch_openiti_texts.py --limit 50
python tools/fetch_openiti_texts.py --limit 1000 --max-mb 20
python tools/fetch_openiti_texts.py --ids openiti-0001,openiti-0005
```

Downloaded files are saved locally under `openiti/texts/` with JSON sidecars containing title, author, OpenITI URI, source URL and licence attribution. They are not automatically committed to GitHub. Oversized files are skipped and existing downloads are not overwritten.

OpenITI texts are predominantly Arabic, not Russian translations or ready-to-publish posts. Translate and review each selected passage separately. OpenITI corpus releases are CC BY-NC-SA 4.0; retain attribution and check underlying edition restrictions.
