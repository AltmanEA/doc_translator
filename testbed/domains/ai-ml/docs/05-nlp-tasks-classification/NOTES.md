# NOTES — Задачи NLP и классификация токенов (Token classification)

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://huggingface.co/course/chapter7/2> / raw: <https://raw.githubusercontent.com/huggingface/course/main/chapters/en/chapter7/section2.mdx> | Hugging Face Course | Apache 2.0 | 2026-11-25 |
| ru | <https://huggingface.co/course/ru/chapter7/2> / raw: <https://raw.githubusercontent.com/huggingface/course/main/chapters/ru/chapter7/section2.mdx> | Hugging Face Course (официальный перевод) | Apache 2.0 | 2026-11-25 |

Оба URL подтверждены фактической загрузкой. Quiz-блоков (`<Question>`, «quiz») в этой главе нет НИ В ОДНОЙ из версий (grep 0/0) — в отличие от пары 03, где они есть только в en. Файл содержит framework-переключатели `{#if fw === 'pt'}` (7×) / `{#if fw === 'tf'}` (1×) в обеих версиях.

Ревизия оригинала: `8b893f0ede6c781045692a7f892f25a0c92b4805`

## Совпадение пар

**Структурно полное совпадение** (вывод `compare_pair.sh`, 2026-11-25): заголовки en 22 = ru 22, все спарены по порядку; fenced-блоки 148 = 148; fw-условия идентичны (`{#if fw === 'pt'}` 7/7, `{#if fw === 'tf'}` 1/1, `<FrameworkSwitchCourse>` 1/1).

Спаренные заголовки (по строкам compare_pair): Token classification → Классификация токенов; Preparing the data → Подготовка данных; The CoNLL-2003 dataset → Датасет CoNLL-2003; Processing the data → Обработка данных; Fine-tuning the model with the `Trainer` API → Дообучение модели с помощью API `Trainer`; Fine-tuning the model with Keras → Дообучение модели с помощью Keras; Data collation → **Сопоставление данных**; Defining the model → Определение модели (дважды, PT и TF ветки); Metrics → Метрики; A custom training loop → Индивидуальный цикл обучения; Preparing everything for training → Подготовка всего к обучению; Training loop → Цикл обучения; Using the fine-tuned model → Использование дообученной модели.

### Ключевые различия (подтверждены грепом)

- **Inference widget**: `grep -ci "inference widget"` — en 5, ru 0. В разделе «Using the fine-tuned model» ru-перевод опускает текст про виджет предсказаний на Model Hub (код pipeline сохранён). Единственное содержательное усечение пары.
- **Перевод заголовка Data collation**: en «Data collation» ↔ ru «Сопоставление данных» (не «коллация»); при этом термин `DataCollatorForTokenClassification` (5/5) и поясняющий текст про коллатор сохранены. Конкурирующие переводы «коллация/сопоставление» — тест на единообразие.
- **Комментарии в коде переведены**: `# Train in mixed-precision float16` → «# Обучение со смешанной точностью float16», `# Replace this with your own checkpoint` → «# Замените это на свою собственную контрольную точку» — перевод комментариев внутри Python-блоков (в отличие от пары 03, где код сохраняется как есть) — тест конвейера на политику «комментарии в коде».

### Совпадения кода
- Идентификаторы и литералы совпадают: `AutoModelForTokenClassification` (9/9), `DataCollatorForTokenClassification` (5/5), `seqeval` (5/5), `PushToHubCallback` (3/3), `aggregation_strategy="simple"` (1/1), `bert-finetuned-ner` (15/15), `conll2003` (2/2).
- Набор уникальных URL в en и ru идентичен (diff пуст).

## Трудные места

1. **Named Entity Recognition (NER)**: общепринятый термин — «распознавание именованных сущностей», часто сокращают до NER.
2. **Part-of-speech tagging (POS)**: «морфологическая разметка» / «синтаксическая тегировка».
3. **Chunking**: «выделение фраз/токенов» — специфический термин.
4. **B-/I-/O-labels**: `B-PER`, `I-ORG` и т.д. — остаются без перевода.
5. **Data collation / DataCollatorForTokenClassification**: термин ML — «коллация данных» / сохраняется английское имя класса.
6. **seqeval**: название библиотеки метрик.
7. **aggregation_strategy="simple"**: параметр pipeline token-classification.

## Что должен сохранить перевод

- Полностью весь код в блоках ```py — каждый символ.
- Все URI: ссылки на датасет conll2003, модель bert-finetuned-ner, arxiv.
- Все YouTube видео ID.
- Выводы моделей: `tensor([[-100, 3, 0, ...]])`, результаты metric.compute().
- Имена классов: `AutoModelForTokenClassification`, `DataCollatorForTokenClassification`, `PushToHubCallback`.
