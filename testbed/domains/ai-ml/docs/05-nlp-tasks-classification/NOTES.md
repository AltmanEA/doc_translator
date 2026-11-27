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

- id: NM-01 | ожидание: перевод | описание: **Named Entity Recognition (NER)**: общепринятый термин — «распознавание именованных сущностей», часто сокращают до NER.
- id: NM-02 | ожидание: перевод | описание: **Part-of-speech tagging (POS)**: «морфологическая разметка» / «синтаксическая тегировка».
- id: NM-03 | ожидание: перевод | описание: **Chunking**: «выделение фраз/токенов» — специфический термин.
- id: NM-04 | ожидание: не-перевод | описание: **B-/I-/O-labels**: `B-PER`, `I-ORG` и т.д. — остаются без перевода.
- id: NM-05 | ожидание: перевод | описание: **Data collation / DataCollatorForTokenClassification**: термин ML — «коллация данных» / сохраняется английское имя класса.
- id: NM-06 | ожидание: перевод | описание: **seqeval**: название библиотеки метрик.
- id: NM-07 | ожидание: перевод | описание: **aggregation_strategy="simple"**: параметр pipeline token-classification.

## Что должен сохранить перевод

```invariants
<iframe src="https://course-demos-bert-finetuned-ner.hf.space" frameBorder="0" height="350" title="Gradio app" class="block dark:hidden container p-0 flex-grow space-iframe" allow="accelerometer; ambient-light-sensor; autoplay; battery; camera; document-domain; encrypted-media; fullscreen; geolocation; gyroscope; layout-animations; legacy-image-formats; magnetometer; microphone; midi; oversized-images; payment; picture-in-picture; publickey-credentials-get; sync-xhr; usb; vr ; wake-lock; xr-spatial-tracking" sandbox="allow-forms allow-modals allow-popups allow-popups-to-escape-sandbox allow-same-origin allow-scripts allow-downloads">
<CourseFloatingBanner chapter={7}
  classNames="absolute z-10 right-0 top-0"
  notebooks={[
    {label: "Google Colab", value: "https://colab.research.google.com/github/huggingface/notebooks/blob/master/course/en/chapter7/section2_pt.ipynb"},
    {label: "Aws Studio", value: "https://studiolab.sagemaker.aws/import/github/huggingface/notebooks/blob/master/course/en/chapter7/section2_pt.ipynb"},
]} />
<CourseFloatingBanner chapter={7}
  classNames="absolute z-10 right-0 top-0"
  notebooks={[
    {label: "Google Colab", value: "https://colab.research.google.com/github/huggingface/notebooks/blob/master/course/en/chapter7/section2_tf.ipynb"},
    {label: "Aws Studio", value: "https://studiolab.sagemaker.aws/import/github/huggingface/notebooks/blob/master/course/en/chapter7/section2_tf.ipynb"},
]} />
<img class="hidden dark:block lg:w-3/5" src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter7/model-eval-bert-finetuned-ner-dark.png" alt="One-hot encoded labels for question answering."/>
<img class="block dark:hidden lg:w-3/5" src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter7/model-eval-bert-finetuned-ner.png" alt="One-hot encoded labels for question answering."/>
https://huggingface.co/huggingface-course/bert-finetuned-ner?text=My+name+is+Sylvain+and+I+work+at+Hugging+Face+in+Brooklyn
https://huggingface.co/transformers/main_classes/data_collator.html#datacollatorfortokenclassification
https://huggingface.co/sgugger/bert-finetuned-ner/commit/26ab21e5b1568f9afeccdaed2d8715f571d786ed'
<a class="flex justify-center" href="/huggingface-course/bert-finetuned-ner">
https://huggingface.co/huggingface-course/bert-finetuned-ner-accelerate
https://huggingface.co/transformers/#supported-frameworks
hub_model_id="huggingface-course/bert-finetuned-ner"
TFAutoModelForTokenClassification.from_pretrained()
"cool_huggingface_user/bert-finetuned-ner"
https://huggingface.co/datasets/conll2003
https://github.com/chakki-works/seqeval
TFAutoModelForSequenceClassification
DataCollatorForTokenClassification
accelerator.pad_across_processes()
<FrameworkSwitchCourse {fw} />
https://huggingface.co/models
"sgugger/bert-finetuned-ner"
<Youtube id="iY2AZYdZAr0"/>
<Youtube id="wVHdVlPScxA"/>
accelerator.unwrap_model()
align_labels_with_tokens()
model.prepare_tf_dataset()
is_split_into_words=True
DataCollatorWithPadding
accelerator.prepare()
get_full_repo_name()
accelerator.save()
create_optimizer()
metric.add_batch()
repo.push_to_hub()
PushToHubCallback
TrainingArguments
compute_metrics()
save_pretrained()
metric.compute()
model_checkpoint
push_to_hub=True
train_dataloader
Trainer.train()
evaluate.load()
model.predict()
tf.data.Dataset
to_tf_dataset()
unwrapped_model
blocking=False
load_dataset()
Dataset.map()
postprocess()
batched=True
torch.save()
model.fit()
ner_feature
ClassLabel
DataLoader
Repository
[!WARNING]
collate_fn
num_labels
output_dir
word_ids()
</iframe>
compile()
gather()
id2label
label2id
is_fast
B-MISC
I-MISC
[!TIP]
AdamW
B-LOC
B-ORG
B-PER
I-LOC
I-ORG
I-PER
[CLS]
[SEP]
##mb
-100
</a>
```
