# NOTES — Датасеты и токенизаторы (Processing the data)

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://huggingface.co/course/chapter3/2> / raw: <https://raw.githubusercontent.com/huggingface/course/main/chapters/en/chapter3/2.mdx> | Hugging Face Course | Apache 2.0 | 2026-11-25 |
| ru | <https://huggingface.co/course/ru/chapter3/2> / raw: <https://raw.githubusercontent.com/huggingface/course/main/chapters/ru/chapter3/2.mdx> | Hugging Face Course (официальный перевод) | Apache 2.0 | 2026-11-25 |

Оба URL подтверждены фактической загрузкой через webfetch. **Примечание**: в оригинальных NOTES пары 04 была опечатка `.mlx` вместо `.mdx` в русском URL — исправлено. RU файл загружается успешно по пути `chapters/ru/chapter3/2.mdx`. EN содержит обновлённую версию с Quiz-блоками, `convert_ids_to_tokens()`, секциями «Try it out», Performance Tips; RU файл загружается, но содержит элементы framework-переключателя Mustache (`{#if fw === 'pt'}...{/if}`), что характерно для официального перевода курса.

Ревизия оригинала: `8b893f0ede6c781045692a7f892f25a0c92b4805`

## Совпадение пар

**Сокращённое соответствие + разветвлённая структура.**

### Структурное совпадение:
Все h2/h3 разделы EN переведены в RU: «Loading a dataset from the Hub» → «Загрузка датасета с Hub», «Tokenization» → «Токенизация», «Applying the tokenizer» → «Применение токенизатора», «Padding and truncation» → «Долгое заполнение и усечение».

### Ключевые различия (по compare_pair.sh и цитатам; проверялись 2026-11-25)

#### Разница структуры фреймворков (главный факт пары):
- EN: `FrameworkSwitchCourse` — 0, `{#if fw === 'pt'}` — 0, `{#if fw === 'tf'}` — 0, «TensorFlow» — 0 вхождений. Это PyTorch-only текст; встречайся в нём раздел «Try it out with TensorFlow» — он был бы найден, но слова «Try it out with TensorFlow» в en нет (есть только реплики `**Try it out!**` ×3, строки 110, 148, 284 — они есть в обеих версиях).
- RU: `FrameworkSwitchCourse` — 1 (строка 1), `{#if fw === 'pt'}` — 6, `{#if fw === 'tf'}` — 2; «TensorFlow» — 3 вхождения, в т.ч. цитата строки 52: «вот как мы будем обучать классификатор последовательности на одном батче с помощью TensorFlow». RU-файл структурно шире en: две фреймворк-ветки кода (`to_tf_dataset()`, `tf.data.Dataset`) вместо одной.
- Код-блоки fenced: en 44 строки-маркера ``` , ru 52 — ru содержит дополнительный TF-код.

#### Отсутствующие элементы RU:
- `Section Quiz`: en строка 290 `## Section Quiz[[section-quiz]]` с 5 вопросами (`### 1.`…`### 5.`, строки 294–390); в ru отсутствует (grep `Section Quiz`/`Викторина` по ru — 0).
- `[!TIP]`: en 9, ru 4 — часть TIP-блоков en не переведена/опущена, включая «Performance Tips» (en 1 вхождение, ru 0).

#### URL-различия (diff набора URL):
- Colab: en указывает `.../course/en/chapter3/section2.ipynb`; ru — две ссылки `.../course/ru/chapter3/section2_pt.ipynb` и `.../section2_tf.ipynb` (следует из двухветочной структуры).
- en содержит `https://huggingface.co/docs/datasets/`, `.../about_arrow` и др., отсутствующие в ru (усечение ссылок).

## Трудные места

- id: NM-01 | ожидание: перевод | описание: **padding / truncation**: термины токенизации — «заполнение» / «усечение»; в коде сохраняются на английском.
- id: NM-02 | ожидание: перевод | описание: **bos_token_id / eos_token_id**: специальные токены начала/конца.
- id: NM-03 | ожидание: перевод | описание: **attention mask**: важная концепция трансформеров.
- id: NM-04 | ожидание: перевод | описание: **convert_ids_to_tokens()**: метод токенизатора.
- id: NM-05 | ожидание: не-перевод | описание: **batching / batch encoding**: параметр `return_tensors="pt"` / `"tf"`.
- id: NM-06 | ожидание: перевод | описание: **add_prefix_space**: специфический параметр токенизатора GPT/Bart.

## Что должен сохранить перевод

```invariants
https://huggingface.co/docs/datasets/package_reference/main_classes#datasets.Dataset.map
https://www.aclweb.org/anthology/I05-5002.pdf
https://huggingface.co/docs/datasets/loading
https://github.com/huggingface/tokenizers
[CLS] sentence1 [SEP] sentence2 [SEP]
https://huggingface.co/datasets
<Youtube id="0u3ioSwev3s"/>
<Youtube id="7q5NyFT8REg"/>
<Youtube id="_BZearw7f0w"/>
https://gluebenchmark.com/
https://arrow.apache.org/
DataCollatorWithPadding
raw_train_dataset
tokenize_function
attention_mask
not_equivalent
token_type_ids
Dataset.map()
data_collator
batched=True
raw_datasets
DatasetDict
ClassLabel
DataLoader
input_ids
num_proc
HF_HOME
[!TIP]
,
```
