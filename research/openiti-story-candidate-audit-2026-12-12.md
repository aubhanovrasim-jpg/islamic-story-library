# OpenITI story candidate audit — 2026-12-12

## Scope and method

A dry-run was performed against 14 additional Arabic OpenITI texts newly registered for the Stories topic. The same extraction rules as the bot were applied: OpenITI heading/page parsing, Arabic-only content, narrative-opening filter, minimum passage length, explicit-content exclusion, and the bot's 1,200-character safe excerpt boundary. The counts below are candidate fragments, not translated or approved posts.

The six original runtime sources had previously yielded 163 candidate fragments in an earlier dry-run. Combining those earlier counts with this run gives 2,533 candidate fragments across 20 audited works. Eight other runtime sources have not yet had a full dry-run.

## Additional works audited

| Work | Candidate fragments |
|---|---:|
| الرياض النضرة في مناقب العشرة — Ар-Рияд ан-надира | 420 |
| القصاص والمذكرين — Аль-Куссас ва-ль-музаккирин | 12 |
| البخلاء — Аль-Бухаля | 75 |
| سيرة عمر بن عبد العزيز — Сират Умар ибн Абд аль-Азиз | 0 |
| نزهة الأبصار في فضائل الأنصار — Нузхат аль-абсар | 25 |
| طبقات علماء إفريقية — Табакат уляма Ифрикии | 190 |
| المعين في طبقات المحدثين — Аль-Му‘ин фи табакат аль-мухаддисин | 0 |
| تقييد العلم — Такйид аль-‘ильм | 0 |
| معجم الشيوخ — Му‘джам аш-шуюх | 0 |
| فضائل فاطمة الزهراء — Фадаиль Фатима аз-Захра | 6 |
| صفة الصفوة — Сифат ас-сафва | 642 |
| معرفة الصحابة — Ма‘рифат ас-сахаба (Ибн Манда) | 547 |
| ذيل تاريخ بغداد — Зейль тарих Багдад (Ибн ад-Дубайси) | 273 |
| ذيل تاريخ بغداد — Зейль тарих Багдад (Ибн ан-Наджжар) | 180 |
| **Total, additional works** | **2,370** |

## Runtime selection

Four zero-yield works were removed from the bot's runtime rotation to avoid repeated downloads that cannot currently produce a candidate:
- Сират Умар ибн Абд аль-Азиз
- Аль-Му‘ин фи табакат аль-мухаддисин
- Такйид аль-‘ильм
- Му‘джам аш-шуюх

They remain documented in the research catalogue. They can be reconsidered after the extractor supports their structure.

## Important limitations

- A candidate fragment is not yet a post.
- Every candidate still needs translation, quality review, duplicate checks, and a source/page attribution check.
- Historical and biographical reports must not be presented as authenticated hadith unless their transmission is separately verified.
- The 2,533 combined figure includes the earlier 163-candidate result for the original six books; those six were not re-fetched in this audit.
- Eight additional runtime works remain unaudited, so the total may change.
- No posts were sent to a Telegram channel by this audit.
