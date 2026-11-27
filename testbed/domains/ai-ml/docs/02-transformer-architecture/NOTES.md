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

- id: NM-01 | ожидание: перевод | описание: **Self-supervised learning**: термин ML. En строка 56: «self-supervised learning»; ru строка 43: «самостоятельного обучения (англ. self-supervised learning)».
- id: NM-02 | ожидание: не-перевод | описание: **zero-shot learning**: en строка 32, в ru строка 31 — `_zero-shot learning_` оставлено латиницей как в оригинале.
- id: NM-03 | ожидание: не-перевод | описание: **attention layer**: en строка 156: «attention layers»; ru строка 147: «слой внимания (англ. attention layer)». Параметр API `attention_mask` остаётся без перевода.
- id: NM-04 | ожидание: не-перевод | описание: **fine-tuning**: в ru используется преимущественно «дообучение» с пояснением `(англ. fine-tuning)` при первом упоминании (ru строка 100).
- id: NM-05 | ожидание: не-перевод | описание: **transfer learning / pretraining**: заголовок h2 EN: `## Transfer Learning`; ru: `## Трансферное обучение`. В тексте ru даются пояснения в скобках.

## Что должен сохранить перевод

```invariants
<img class="hidden dark:block" src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter1/causal_modeling-dark.svg" alt="Example of causal language modeling in which the next word from a sentence is predicted.">
<img class="hidden dark:block" src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter1/masked_modeling-dark.svg" alt="Example of masked language modeling in which a masked word from a sentence is predicted.">
<img class="block dark:hidden" src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter1/causal_modeling.svg" alt="Example of causal language modeling in which the next word from a sentence is predicted.">
<img class="block dark:hidden" src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter1/masked_modeling.svg" alt="Example of masked language modeling in which a masked word from a sentence is predicted.">
<img class="hidden dark:block" src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter1/finetuning-dark.svg" alt="The fine-tuning of a language model is cheaper than pretraining in both time and money.">
<img class="block dark:hidden" src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter1/finetuning.svg" alt="The fine-tuning of a language model is cheaper than pretraining in both time and money.">
<img class="hidden dark:block" src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter1/pretraining-dark.svg" alt="The pretraining of a language model is costly in both time and money.">
<img class="block dark:hidden" src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter1/pretraining.svg" alt="The pretraining of a language model is costly in both time and money.">
<img class="hidden dark:block" src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter1/carbon_footprint-dark.svg" alt="The carbon footprint of a large language model.">
<img class="hidden dark:block" src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter1/transformers_chrono-dark.svg" alt="A brief chronology of Transformers models.">
<img class="block dark:hidden" src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter1/carbon_footprint.svg" alt="The carbon footprint of a large language model.">
<img class="block dark:hidden" src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter1/transformers_chrono.svg" alt="A brief chronology of Transformers models.">
<img class="hidden dark:block" src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter1/transformers_blocks-dark.svg" alt="Architecture of a Transformers models">
<img class="block dark:hidden" src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter1/transformers_blocks.svg" alt="Architecture of a Transformers models">
<img class="hidden dark:block" src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter1/transformers-dark.svg" alt="Architecture of a Transformers models">
<img src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter1/model_parameters.png" alt="Number of parameters of recent Transformers models" width="90%">
<img class="block dark:hidden" src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter1/transformers.svg" alt="Architecture of a Transformers models">
https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf
https://cdn.openai.com/research-covers/language-unsupervised/language_understanding_paper.pdf
<CourseFloatingBanner
    chapter={1}
    classNames="absolute z-10 right-0 top-0"
/>
https://huggingface.co/blog/carbon-emissions-on-the-hub
https://huggingface.co/docs/hub/model-cards-co2
<div class="flex justify-center">
https://arxiv.org/abs/1706.03762
https://arxiv.org/abs/1810.04805
https://mlco2.github.io/impact/
<Youtube id="BqqfQnyjmgg" />
<Youtube id="H39Z_720T5s" />
<Youtube id="ftWlj4FBHTg"/>
https://codecarbon.io/
bert-base-cased
emissions.csv
DistilBERT
</div>
GPT-2
GPT-3
```
