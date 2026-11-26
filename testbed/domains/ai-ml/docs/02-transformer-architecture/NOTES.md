# NOTES — Архитектура трансформера (How do Transformers work?)

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://huggingface.co/course/chapter1/4> / raw: <https://raw.githubusercontent.com/huggingface/course/main/chapters/en/chapter1/4.mdx> | Hugging Face Course | Apache 2.0 | 2026-11-25 |
| ru | <https://huggingface.co/learn/co-course/chapter1/4> / raw: <https://raw.githubusercontent.com/huggingface/course/main/chapters/ru/chapter1/4.mdx> | Hugging Face Course (официальный перевод) | Apache 2.0 | 2026-11-25 |

Оба URL подтверждены фактической загрузкой через webfetch. EN содержит обновлённую версию с расширенным списком моделей (SmolLM2, Mistral, Gemma и т.д.) и видео YouTube; RU файл использует более старую версию текста (см. ниже).

Ревизия оригинала: `8b893f0ede6c781045692a7f892f25a0c92b4805`

## Совпадение пар

**Сокращённое соответствие + существенное расхождение контента.**

### Структурное совпадение:
Заголовки h2 переведены в RU и сохранены в том же порядке: «A bit of Transformer history» → «Немного истории», «Transformers are language models» → «Трансформеры - языковые модели», «Transfer Learning» → «Трансферное обучение», «General Transformer architecture» → «Общая архитектура», «Attention layers» → «Введение» (неточный перевод заголовка), «The original architecture» → «Первоначальная архитектура», «Architectures vs. checkpoints» → «Архитектуры и чекпоинты». Сравнение показывает 9 заголовков h2 в en, 10 в ru (поскольку раздел «Attention layers» получил отдельный подзаголовок).

### Ключевые различия

- **[!WARNING] отсутствует в RU.** EN строка 10–11 содержит блок:
  ```
  > [!WARNING]
  > 🚀 We're taking things up a notch here...
  ```
  В RU его нет. compare_pair.sh фиксирует: `[!WARNING] en:1 ru:0`, маркер «!! только в en».

- **Разные исторические списки моделей.** EN перечисляет 10 моделей от GPT до SmolLM2 (ноябрь 2024): GPT, BERT, GPT-2, T5, GPT-3, InstructGPT, Llama, Mistral, Gemma 2, SmolLM2. RU перечисляет 7: GPT, BERT, GPT-2, DistilBERT, BART, T5, GPT-3. Факт: SmolLM2 встречается в en ровно 1 раз (строка 42: `[SmolLM2](https://huggingface.co/papers/2502.02737)`); в ru — 0 вхождений. В Ru добавлены DistilBERT и BART, которых нет в EN.

- **Отсутствие framework-переключателей Mustache.** Оба файла имеют `FrameworkSwitchCourse` по 1 шт., но `{#if fw === 'pt'}` — 0 во всех версиях, `{#if fw === 'tf'}` — 0 во всех версиях. Это означает, что в данной статье нет ветвления PyTorch/TensorFlow.

- **YouTube видео.** `<Youtube>`: en:3, ru:3 — совпадает (ID: `ftWlj4FBHTg`, `BqqfQnyjmgg`, `H39Z_720T5s`).

- **Различия в тексте классификации.** EN разделяет модели на три семейства («Encoder-only», «Decoder-only», «Encoder-decoder» — строки 148–150); RU описывает это иначе, называя «Модели-кодировщики», «Модели-декодировщики», «Модели типа "кодировщик-декодировщик"».

### Особые конструкции
- `<CourseFloatingBanner chapter={1}>` присутствует в обоих файлах (en строка 3, ru строка 3).

## Трудные места

1. **Self-supervised learning**: термин ML. En строка 56: «self-supervised learning»; ru строка 43: «самостоятельного обучения (англ. self-supervised learning)».
2. **zero-shot learning**: en строка 32, в ru строка 31 — `_zero-shot learning_` оставлено латиницей как в оригинале.
3. **attention layer**: en строка 156: «attention layers»; ru строка 147: «слой внимания (англ. attention layer)». Параметр API `attention_mask` остаётся без перевода.
4. **fine-tuning**: в ru используется преимущественно «дообучение» с пояснением `(англ. fine-tuning)` при первом упоминании (ru строка 100).
5. **transfer learning / pretraining**: заголовок h2 EN: `## Transfer Learning`; ru: `## Трансферное обучение`. В тексте ru даются пояснения в скобках.

## Что должен сохранить перевод

- Все URI: arxiv (`https://arxiv.org/abs/...`), huggingface.co/papers (`https://huggingface.co/papers/...`), cdn.openai.com (`https://cdn.openai.com/research-covers/...`), huggingface.co/datasets/... — все ссылки идентифицируемы в diff URL (en:32 уникальных, ru:29).
- YouTube-видео ID: `ftWlj4FBHTg`, `BqqfQnyjmgg`, `H39Z_720T5s` — все три в обеих версиях.
- `<CourseFloatingBanner chapter={1}>` блоки целиком — атрибуты identical.
- Названия моделей: `bert-base-cased`, `DistilBERT`, `BART`, `SmolLM2`, `Gemma 2`, `Llama`, `Mistral`, `InstructGPT`, `GPT`, `GPT-2`, `GPT-3`, `T5`, `BERT`.
- Имена параметров API в коде: `is_fast`, `from_pretrained()`.
