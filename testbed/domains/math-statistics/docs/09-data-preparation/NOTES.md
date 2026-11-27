# NOTES — Подготовка данных / Data Preparation

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://raw.githubusercontent.com/microsoft/Data-Science-For-Beginners/4d2ac427ad6f022e73a75c4f46a28bbb7978ec3f/2-Working-With-Data/08-data-preparation/README.md> | Microsoft, Data-Science-For-Beginners | MIT (<https://github.com/microsoft/Data-Science-For-Beginners/blob/main/LICENSE>) | 2026-11-25 |
| ru | <https://raw.githubusercontent.com/microsoft/Data-Science-For-Beginners/4d2ac427ad6f022e73a75c4f46a28bbb7978ec3f/translations/ru/2-Working-With-Data/08-data-preparation/README.md> | Microsoft, Data-Science-For-Beginners (официальный перевод сообщества) | MIT | 2026-11-25 |

SHA main: `4d2ac427ad6f022e73a75c4f46a28bbb7978ec3f` (Lee Stott, 2026-07-17, «Merge pull request #798 from microsoft/update-translations»). Оба файла — побайтовые копии источников на закреплённой ревизии SHA (проверено `diff`, пусто; `check_pair.sh`: added=0, verdict OK). Способ передачи: raw-побайтово.

## Совпадение пар

**Результат `bash compare_pair.sh /home/pn/projects/doc_translator/testbed/domains/math-statistics/docs/09-data-preparation`:**

- Размеры: en 17463 байт, 335 строк, слов~2514 / ru 28403 байт, 335 строк, слов~2273
- Заголовки en vs ru (по порядку): en 11, ru 11 — все пары совпадают по содержанию:
  - `# Working with Data: Data Preparation` ↔ `# Работа с данными: Подготовка данных`
  - `## [Pre-Lecture Quiz](https://ff-quizzes.netlify.app/en/ds/quiz/14)` ↔ `## [Тест перед лекцией](https://ff-quizzes.netlify.app/en/ds/quiz/14)`
  - `## The importance of cleaning data` ↔ `## Важность очистки данных`
  - `## Common cleaning goals and strategies` ↔ `## Общие цели и стратегии очистки`
  - `## Exploring DataFrame information` ↔ `## Исследование информации в DataFrame`
  - `## Dealing with Missing Data` ↔ `## Работа с отсутствующими данными`
  - `## Removing duplicate data` ↔ `## Удаление дублированных данных`
  - `## 🚀 Challenge` ↔ `## 🚀 Задание`
  - `## [Post-lecture quiz](https://ff-quizzes.netlify.app/en/ds/quiz/15)` ↔ `## [Тест после лекции](https://ff-quizzes.netlify.app/en/ds/quiz/15)`
  - `## Review & Self Study` ↔ `## Обзор и самостоятельное изучение`
  - `## Assignment` ↔ `## Задание`
- Код-блоки: en fenced 72, ru fenced 72 — одинаково.
- Условия фреймворка (HF-style): 0/0.
- Идентичные строки: 269 из 278 строк ru дословно совпадают с en.
- CJK-строки: 0.
- Латиница подряд (>40, вне URL/кода): кандидатов неотпереведённого нет.
- Уникальные URL: en 11, ru 12 (ru добавлен `https://github.com/Azure/co-op-translator` — встроенный комментарий/метка координатора Microsoft, не переводится).
- Diff URL доступен по запросу скрипта compare_pair.sh.

## Трудные места

- id: NM-01 | ожидание: не-перевод | описание: **DataFrame / DataFrame** — собственное имя класса pandas. В ru встречается как `DataFrame`, так и `dataframe`. Контекст 09-en L32: «stored in pandas DataFrames» / L34: «the content present in a `DataFrame`». Контекст 09-ru L51: «контент, присутствующий в `DataFrame`».
- id: NM-02 | ожидание: не-перевод | описание: **pd.** / `pandas` — ссылка на библиотеку, не переводится. Часто в коде: `pd.DataFrame(...)`, `pd.read_csv(...)` и т.д.
- id: NM-03 | ожидание: перевод | описание: **Missing Data / отсутствующие данные** — раздел 09-en L29: «Missing Data can cause inaccuracies as well as weak or biased results»; в ru L29: «Отсутствующие данные могут приводить к неточностям...». Это статистический термин, а не просто «нет данных».
- id: NM-04 | ожидание: не-перевод | описание: **null / Non-Null Count** — вывод `info()` содержит технические строки: L60 `# Column Non-Null Count Dtype`. Это вывод Python/Pandas, не переводится.
- id: NM-05 | ожидание: не-перевод | описание: **np.nan** — константа numpy «не число», встречающаяся в коде. 09-en L38: «`np.nan` to the value you want to fill in». Не переводится.
- id: NM-06 | ожидание: не-перевод | описание: **duplicated / drop_duplicates** — методы pandas. 09-en L268: «using the `duplicated` method in pandas»; L291: «example4.drop_duplicates()». Ru: метод `duplicated`, функция `drop_duplicates()`.
- id: NM-07 | ожидание: не-перевод | описание: **iris dataset** — название датасета, код L43: `iris_df = pd.DataFrame(data=iris['data'], columns=iris['feature_names'])`. `feature_names` — ключи словаря, не переводятся.
- id: NM-08 | ожидание: не-перевод | описание: **Non-Null Count / Dtype** — метрики вывода pandas `info()` — технические термины pandas, не переводимые (L58-63 обоих файлов идентичны).
- id: NM-09 | ожидание: не-перевод | описание: **URL-маркеры UTM**: `WT.mc_id=academic-*` — в ссылках на Kaggle, Azure, ff-quizzes.netlify.app сохраняются.
- id: NM-10 | ожидание: не-перевод | описание: **Модуль notebook.ipynb** — внутренний файл урока, путь `notebook.ipynb` не переводится (en L12: «[demonstrated in the notebook](notebook.ipynb)»).

## Что должен сохранить перевод

```invariants
https://github.com/microsoft/Data-Science-For-Beginners/blob/main/2-Working-With-Data/08-data-preparation/notebook.ipynb
https://github.com/microsoft/Data-Science-For-Beginners/blob/main/4-Data-Science-Lifecycle/15-analyzing/notebook.ipynb
https://github.com/microsoft/Data-Science-For-Beginners/tree/main/2-Working-With-Data/07-python#dataframe
https://github.com/microsoft/Data-Science-For-Beginners/tree/main/4-Data-Science-Lifecycle/15-analyzing
https://www.kaggle.com/rtatman/data-cleaning-challenge-scale-and-normalize-data
https://www.kaggle.com/rtatman/data-cleaning-challenge-parsing-dates/
https://ff-quizzes.netlify.app/en/ds/quiz/14
https://ff-quizzes.netlify.app/en/ds/quiz/15
https://pandas.pydata.org/
https://sketchthedocs.dev
https://twitter.com/nitya
drop_duplicates()
Non-Null Count
duplicated()
RangeIndex
DataFrame
notnull()
dropna()
isnull()
float64
iris_df
Series
head()
info()
np.nan
tail()
Dtype
numpy
None
NaN
```
