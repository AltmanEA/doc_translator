# NOTES — Дообучение и цикл обучения (Fine-tuning a model with the Trainer API)

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://huggingface.co/course/chapter3/3> / raw: <https://raw.githubusercontent.com/huggingface/course/main/chapters/en/chapter3/3.mdx> | Hugging Face Course | Apache 2.0 | 2026-11-25 |
| ru | <https://huggingface.co/course/ru/chapter3/3> / raw: <https://raw.githubusercontent.com/huggingface/course/main/chapters/ru/chapter3/3.mdx> | Hugging Face Course (официальный перевод) | Apache 2.0 | 2026-11-25 |

Оба URL подтверждены фактической загрузкой через webfetch. EN содержит обновлённую версию с Quiz-блоками, секциями «Advanced Training Features» (fp16, gradient accumulation), Performance Tips; RU файл загружается по тому же паттерну, но **имеет существенные расхождения в коде** (см. ниже).

Ревизия оригинала: `8b893f0ede6c781045692a7f892f25a0c92b4805`

## Совпадение пар

**Сокращённое соответствие + различия в коде.**

### Структурное совпадение:
Все h2/h3 разделы EN переведены в RU до раздела «Evaluation» включительно. После «Evaluation» EN содержит дополнительные крупные блоки, которые отсутствуют в RU:

EN полные разделы: Training → Model → Trainer → Evaluation → Advanced Training Features → Quiz → Key Takeaways.
RU заканчивается после секции «Валидация», далее идёт прямой переход к пояснению PyTorch без блока «Advanced».

### Ключевые различия

#### API-несоответствия Trainer:
- EN использует новый параметр `processing_class=tokenizer`; RU использует устаревший `tokenizer=tokenizer`.
- EN указывает `eval_strategy="epoch"` для evaluation; RU указывает `evaluation_strategy="epoch"` — это два разных имени одного и того же аргумента в API Trainer.
- EN использует `TrainingArguments("test-trainer", eval_strategy="epoch")` во втором Trainer; RU — `TrainingArguments("test-trainer", evaluation_strategy="epoch")`.

#### Удалённые разделы EN в RU:
- Полный блок «Advanced Training Features» (fp16, gradient_accumulation_steps, per_device_train_batch_size, save_strategy, load_best_model_at_end) отсутствует.
- Все 6 Quiz-блоков (`<Question>`) удалены.
- Итоговый блок `[!TIP] Key Takeaways` удалён.

#### Сохранённые элементы:
- YouTube видео ID, `<CourseFloatingBanner>` блоки — совпадают.
- Ссылки на документацию Transformers, Evaluate сохранены.
- Все числовые результаты (accuracy 85.78%, F1 89.97%) — совпадают.

## Трудные места

- id: NM-01 | ожидание: перевод | описание: **eval_strategy vs evaluation_strategy**: разные имена одного аргумента в Trainer API; EN использует новое имя (с 2023 года), RU — старое.
- id: NM-02 | ожидание: перевод | описание: **processing_class vs tokenizer**: аналогично, новый параметр vs старый.
- id: NM-03 | ожидание: перевод | описание: **compute_metrics()**: функция вычисления метрик — ключевой интерфейс оценки при обучении.
- id: NM-04 | ожидание: перевод | описание: **mixed precision training (fp16)**: обучение со смешанной точностью — специфичный термин ML.
- id: NM-05 | ожидание: перевод | описание: **gradient accumulation**: накопление градиентов — техник оптимизации.

## Что должен сохранить перевод

```invariants
https://github.com/huggingface/evaluate/
https://arxiv.org/pdf/1810.04805.pdf
AutoModelForSequenceClassification
https://colab.research.google.com/
<FrameworkSwitchCourse {fw} />
<Youtube id="nvBXf7s7vTI"/>
data_collator=data_collator
DataCollatorWithPadding
Trainer.predict()
TrainingArguments
compute_metrics()
compute_metric()
push_to_hub=True
Trainer.train()
evaluate.load()
EvalPrediction
training_args
eval_steps
compute()
label_ids
[!TIP]
,
```
