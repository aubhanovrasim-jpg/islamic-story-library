# OpenITI story candidate audit — 2026-12-12

## Scope and method

A dry-run was performed against the Arabic OpenITI texts registered for the Stories topic. The same extraction rules as the bot were applied: OpenITI heading/page parsing, Arabic-only content, narrative-opening filter, minimum passage length, explicit-content exclusion, and the bot's 1,200-character safe excerpt boundary. Counts below are candidate fragments, not translated or approved posts.

The first audit covered 20 works (16 with candidates and four with zero yield) and yielded 2,533 candidate fragments (including the earlier 163 candidates from the original six works). A further audit checked 12 additional raw OpenITI texts. Ten produced candidates; two produced none under the current extractor and were excluded from runtime rotation. The 10 productive works yielded 951 more candidate fragments.

**Combined audited total: 3,484 candidate fragments across 30 audited works (26 yielded candidates; four yielded zero).**

## Earlier audited works

The previous audit included these 14 additional works:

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

## Newly audited OpenITI works

The following 12 raw text URLs were fetched successfully and passed through the current extractor. The two zero-yield texts were not kept in the bot's runtime source rotation.

| Work | Author | Candidate fragments |
|---|---|---:|
| تاريخ المدينة — Тарих аль-Мадина | Умар ибн Шабба | 115 |
| أخبار مكة — Ахбар Макка | Аль-Азраки | 1 |
| عيون الأثر — Уюн аль-асар | Ибн Саййид ан-Нас | 286 |
| الشفا — Аш-Шифа | Кади Ийяд | 117 |
| دلائل النبوة — Даляиль ан-нубувва | Абу Ну‘айм аль-Исфахани | 85 |
| الدرر في اختصار المغازي والسير — Ад-Дурар | Ибн Абд аль-Барр | 59 |
| دلائل النبوة — Даляиль ан-нубувва | Аль-Байхаки | 2 |
| دلائل النبوة — Даляиль ан-нубувва | Аль-Мустагфири | 8 |
| الدرة الثمينة في أخبار المدينة — Ад-Дурра ас-самина | Ибн ан-Наджжар | 102 |
| الطبقات السنية في تراجم الحنفية — Ат-Табакат ас-суннийя | Такы ад-Дин аль-Газзи | 176 |
| **Total, productive new works** | | **951** |

Two fetched texts yielded zero candidates under the current narrative-opening filter and were excluded from runtime rotation:
- دلائل النبوة — Каввам ас-Сунна аль-Исфахани.
- الزهد — Абдуллах ибн аль-Мубарак.

## Runtime selection and publication rules

- A candidate fragment is not yet a post.
- The bot translates OpenITI fragments when selected; a failed translation does not create a publication.
- HadeethEnc material uses its existing Russian translation and is kept separate from OpenITI machine-translated historical fragments.
- Every candidate still needs translation quality review, duplicate checks, and source/page attribution.
- Historical and biographical reports must not be presented as authenticated hadith unless their transmission is separately verified.
- A single post is kept within Telegram's message limit; oversized passages are rejected rather than silently cut.
- No posts were sent to a Telegram channel by this audit.

## Important limitations

The combined 3,484 figure is an extraction-candidate count, not a count of ready-to-publish posts. Some fragments may be incomplete, repeated across works, or unsuitable after translation review. The number of usable posts will be lower after those checks. The current audit does not certify the historical authenticity of literary or biographical reports.
