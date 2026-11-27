# NOTES — Отладка и устранение ошибок (What to do when you get an error)

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://huggingface.co/course/chapter8/2> / raw: <https://raw.githubusercontent.com/huggingface/course/main/chapters/en/chapter8/2.mdx> | Hugging Face Course | Apache 2.0 | 2026-11-25 |
| ru | <https://huggingface.co/course/ru/chapter8/2> / raw: <https://raw.githubusercontent.com/huggingface/course/main/chapters/ru/chapter8/2.mdx> | Hugging Face Course (официальный перевод) | Apache 2.0 | 2026-11-25 |

Оба URL подтверждены фактической загрузкой через webfetch. EN содержит подробный long-format traceback с примерами; RU файл загружается по тому же паттерну, но **содержит существенно сокращённый код** (см. ниже).

Ревизия оригинала: `8b893f0ede6c781045692a7f892f25a0c92b4805`

## Совпадение пар

**Сокращённое соответствие + существенное сокращение кода в RU.**

### Структурное совпадение:
Все h2/h3 разделы EN переведены в RU: «Debugging the pipeline from 🤗 Transformers» → «Отладка пайплайна», «An error in the data preprocessing step» → «Ошибка на этапе препроцессинга», «Fixing the data preprocessing step» → «Исправление препроцессинга», «A shape mismatch error in PyTorch» → «Ошибка рассогласования размерностей в PyTorch», «A model outputting strange results» → «Модель выдаёт странные результаты», «The model is not performing well enough» → «Модель работает недостаточно хорошо».

### Ключевые различия

#### Укороченные блоки кода:
RU обрезает многие блоки Python-кода — например, блок загрузки модели с полной функцией `copy_repository_template()` укорочен: переменная `model_name` заменена на `имя_модели`, а сам блок кода сокращён. Строковые литералы (сообщения, prompt) переведены или частично переведены.

#### Синтаксические ошибки RU:
- **Строка 5**: `notebook={[...]}` вместо `notebooks={[...]}` — пропущена буква `s`.
- **Строка 7**: `{label: "Aws Studio", значение: "..."}` — ключ объекта `значение` вместо английского `value`. Это делает объект невалидным для Svelte/Jinja template и может нарушить рендеринг.
- **Строки 41, 45**: Переменные `model_name` → `имя_модели` в Python-блоках. Python не поддерживает русские идентификаторы в стандартном режиме, это может вызвать ошибку при исполнении.

#### Кодовые дефекты официального перевода (подтверждены грепом, они в файле-источнике, не наши):
- `notebook={[` (ед. число) вместо `notebooks={[` — строка 5; в en корректно `notebooks={[`.
- Ключ объекта `значение:` вместо `value:` (строка 7, строка со `"Aws Studio"`).
- `имя_модели` вместо `model_name` в Python-блоках (строки 41, 45) — в en `model_name` (4 вхождения), в ru 2.
Все три — defect-ловушка для конвейера: «Разбор» не должен «починить» их молча, а переводчик — не переводить идентификаторы.

## Трудные места

- id: NM-01 | ожидание: перевод | описание: **traceback / stack trace**: термин отладки — «стек вызовов» / оставляется как traceback.
- id: NM-02 | ожидание: перевод | описание: **OSError**: конкретное имя исключения Python.
- id: NM-03 | ожидание: перевод | описание: **mixed_float16 / mixed precision**: термины оптимизации обучения.
- id: NM-04 | ожидание: перевод | описание: **PushToHubCallback**: класс callback'ов TensorFlow/Transformers.
- id: NM-05 | ожидание: перевод | описание: **CPU vs GPU memory errors**: специфика ошибок памяти.
- id: NM-06 | ожидание: перевод | описание: **shape mismatch**: рассогласование размерностей тензоров.

## Что должен сохранить перевод

```invariants
<img src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter8/stack-overflow.png" alt="An answer from Stack Overflow." width="100%"/>
<img src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter8/wrong-model-id.png" alt="The wrong model name." width="100%"/>
<img src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter8/true-model-id.png" alt="The right model name." width="100%"/>
<img src="https://huggingface.co/datasets/huggingface-course/documentation-images/resolve/main/en/chapter8/traceback.png" alt="A Python traceback." width="100%"/>
https://stackoverflow.com/search?q=AttributeError%3A+%27list%27+object+has+no+attribute+%27size%27&s=c15ec54c-63cb-481d-a749-408920073e8f
https://studiolab.sagemaker.aws/import/github/huggingface/notebooks/blob/master/course/en/chapter8/section2.ipynb"},
https://colab.research.google.com/github/huggingface/notebooks/blob/master/course/en/chapter8/section2.ipynb"},
https://huggingface.co/lewtun/distilbert-base-uncased-finetuned-squad-d5716d28
https://stackoverflow.com/search?q=OSError%3A+Can%27t+load+config+for+
https://huggingface.co/distilbert-base-uncased
'list' object has no attribute 'size'
<div class="flex justify-center">
https://discuss.huggingface.co/
OSError: Can't load config for
https://huggingface.co/models'
<Youtube id="5PkZ4rbHL6c"/>
<Youtube id="rSPyvPw0p9k"/>
copy_repository_template()
return_tensors='pt'
list_repo_files()
input_ids.size()
AutoModelForXxx
huggingface_hub
model(**inputs)
Tensor.size()
push_to_hub()
AutoConfig
[!WARNING]
<module>
</div>
[!TIP]
-->
```
