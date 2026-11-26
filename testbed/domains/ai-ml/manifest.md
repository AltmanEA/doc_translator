# Manifest ai-ml — домен «ИИ / машинное обучение»

Все файлы — побайтовые копии официальных источников; способ верификации — `raw-побайтово`
(см. NOTES каждой пары, там же закреплённые ревизии). Объёмы — слова прозы вне fenced-блоков
(счётчик `testbed/tools/prose_words.py`, пересчитано по фактическим файлам 2026-11-25).

| NN | тема | язык | эталон | объём слов (проза) | источник | лицензия | трудные места |
|---|---|---|---|---|---|---|---|
| 01 | Предобученные крупные языковые модели | en | docs/01-prompting-and-perplexity/en.md | 674 | microsoft/AI-For-Beginners `1ff3c870` | MIT | перплексия; `$$…$$`-формулы (в ru обёртки теряются — тест); UTM-маркеры `WT.mc_id=` в URL |
| 01 | — | ru | docs/01-prompting-and-perplexity/ru.md | 598 | microsoft/AI-For-Beginners `1ff3c870` (перевод сообщества) | MIT | «внутренний метрик» (опечатка источника); zero-shot/few-shot латиницей |
| 02 | Как работают трансформеры | en | docs/02-transformer-architecture/en.md | 2462 | huggingface/course `8b893f0e` | Apache-2.0 | attention; SmolLM2 (в en есть, в ru нет — старая редакция перевода); `[!WARNING]` есть только в en |
| 02 | — | ru | docs/02-transformer-architecture/ru.md | 1989 | huggingface/course `8b893f0e` | Apache-2.0 | расхождение версий контента en/ru (не перевод vs оригинал, а разные редакции) |
| 03 | Дообучение: Trainer API и цикл обучения | en | docs/03-finetuning-training-loop/en.md | 1506 | huggingface/course `8b893f0e` | Apache-2.0 | `eval_strategy`, `processing_class`, `compute_metrics()`; 6 блоков `<Question>` в en |
| 03 | — | ru | docs/03-finetuning-training-loop/ru.md | 956 | huggingface/course `8b893f0e` | Apache-2.0 | все 6 `<Question>` в ru отсутствуют; устаревшие API-имена в ru-коде |
| 04 | Датасеты и токенизаторы | en | docs/04-datasets-tokenizers/en.md | 2285 | huggingface/course `8b893f0e` | Apache-2.0 | `padding`/`truncation`, `bos_token_id`; в en нет TF-развилки |
| 04 | — | ru | docs/04-datasets-tokenizers/ru.md | 1942 | huggingface/course `8b893f0e` | Apache-2.0 | ru структурно шире en: `{#if fw === 'pt'}`×5 + `{#if fw === 'tf'}`×2 против 0 в en |
| 05 | Классификация токенов (NER) | en | docs/05-nlp-tasks-classification/en.md | 4448 | huggingface/course `8b893f0e` | Apache-2.0 | `seqeval`, `DataCollatorForTokenClassification`, B-/I-/O-метки |
| 05 | — | ru | docs/05-nlp-tasks-classification/ru.md | 3837 | huggingface/course `8b893f0e` | Apache-2.0 | разметка именованных сущностей в прозе; `<Question>` нет ни в en, ни в ru (не тестировать) |
| 06 | Отладка ошибок обучения | en | docs/06-debugging-troubleshooting/en.md | 1621 | huggingface/course `8b893f0e` | Apache-2.0 | traceback, shape mismatch, mixed_float16 |
| 06 | — | ru | docs/06-debugging-troubleshooting/ru.md | 1339 | huggingface/course `8b893f0e` | Apache-2.0 | ДЕФЕКТЫ ОФИЦ. ПЕРЕВОДА (тест): `notebook={[` vs `notebooks={[`, ключ `значение:` vs `value:`, `имя_модели` vs `model_name` |
| 07 | Развёртывание демо на Gradio | en | docs/07-deployment-gradio/en.md | 661 | huggingface/course `8b893f0e` | Apache-2.0 | `Interface`, `Textbox`, `launch()` |
| 07 | — | ru | docs/07-deployment-gradio/ru.md | 603 | huggingface/course `8b893f0e` | Apache-2.0 | минимальные расхождения |

## Примечания по парам

- **01**: структура совпадает полностью (8 заголовков, 29/30 дословно общих строк); ключевой
  тест — MathJax-обёртки `$$…$$`, теряющиеся в ru-источнике, и UTM-маркеры в URL.
- **02**: ru-перевод отстал по редакции: SmolLM2 и `[!WARNING]` присутствуют только в en.
  Это расхождение версий источника, а не переводческая ошибка — для конвейера тест на то,
  что «Разбор» не должен додумывать недостающее.
- **03**: полный тест на модальность фреймворк-условий и удалённые в ru quiz-блоки.
- **04**: ru шире en (две фреймворк-ветки кода вместо одной) — обратный случай усечения,
  проверка на то, что конвейер не «схлопывает» дублирующийся код.
- **05**: самый большой файл домена (en 44 КБ); `<Question>`-блоков нет НИ В ОДНОЙ версии
  (в отличие от 03 — проверено grep'ом, не тестировать отсутствие).
- **06**: содержит три подтверждённых дефекта официального перевода в коде (`notebook=`,
  `значение:`, `имя_модели`) — эталонная ловушка: перевод идентификаторов и «починка» синтаксиса
  молча = провал конвейера.
- **07**: короткая пара-контроль (661/603 слова) для быстрых регрессионных прогонов.
