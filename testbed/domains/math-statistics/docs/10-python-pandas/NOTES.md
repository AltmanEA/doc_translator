# NOTES — Python и библиотека Pandas / Working with Data: Python and the Pandas Library

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://raw.githubusercontent.com/microsoft/Data-Science-For-Beginners/4d2ac427ad6f022e73a75c4f46a28bbb7978ec3f/2-Working-With-Data/07-python/README.md> | Microsoft, Data-Science-For-Beginners | MIT (<https://github.com/microsoft/Data-Science-For-Beginners/blob/main/LICENSE>) | 2026-11-25 |
| ru | <https://raw.githubusercontent.com/microsoft/Data-Science-For-Beginners/4d2ac427ad6f022e73a75c4f46a28bbb7978ec3f/translations/ru/2-Working-With-Data/07-python/README.md> | Microsoft, Data-Science-For-Beginners (официальный перевод сообщества) | MIT | 2026-11-25 |

SHA main: `4d2ac427ad6f022e73a75c4f46a28bbb7978ec3f` (Lee Stott, 2026-07-17). Оба файла — побайтовые копии источников на закреплённой ревизии SHA (проверено `diff`, пусто; `check_pair.sh`: added=0, verdict OK для обеих версий). Способ передачи: raw-побайтово.

## Совпадение пар

**Результат `bash compare_pair.sh /home/pn/projects/doc_translator/testbed/domains/math-statistics/docs/10-python-pandas`:**

- Размеры: en 20878 байт, 280 строк, слов~2987 / ru 34260 байт, 287 строк, слов~2680
- Заголовки en vs ru (по порядку): en 18, ru 18 — все пары совпадают по содержанию:
  - `# Working with Data: Python and the Pandas Library` ↔ `# Работа с данными: Python и библиотека Pandas`
  - `## [Pre-lecture quiz](https://ff-quizzes.netlify.app/en/ds/quiz/12)` ↔ `## [Викторина перед лекцией](https://ff-quizzes.netlify.app/en/ds/quiz/12)`
  - `## Tabular Data and Dataframes` ↔ `## Табличные данные и DataFrame`
  - `### Series` ↔ `### Series`
  - `### DataFrame` ↔ `### DataFrame`
  - `# Wrong code -> df['ADescr'] = "Low" if df['A'] < 5 else "Hi"` ↔ `# Неправильный код -> df['ADescr'] = "Low" если df['A'] < 5 иначе "Hi"`
  - `# or` ↔ `# или`
  - `### Getting Data` ↔ `### Получение данных`
  - `### Printing and Plotting` ↔ `### Печать и построение графиков`
  - `## 🚀 Challenge 1: Analyzing COVID Spread` ↔ `## 🚀 Задание 1: Анализ распространения COVID`
  - `## Working with Unstructured Data` ↔ `## Работа с неструктурированными данными`
  - `## 🚀 Challenge 2: Analyzing COVID Papers` ↔ `## 🚀 Задание 2: Анализ COVID-статей`
  - `## Processing Image Data` ↔ `## Обработка изображений`
  - `## Conclusion` ↔ `## Заключение`
  - `## [Post-lecture quiz](https://ff-quizzes.netlify.app/en/ds/quiz/13)` ↔ `## [Викторина после лекции](https://ff-quizzes.netlify.app/en/ds/quiz/13)`
  - `## Review & Self Study` ↔ `## Обзор и самостоятельное изучение`
  - `## Assignment` ↔ `## Задание`
  - `## Credits` ↔ `## Благодарности`
- Код-блоки: en fenced 30, ru fenced 30.
- Условия фреймворка (HF-style): 0/0.
- Идентичные строки: 176 из 206 строк ru дословно совпадают с en.
- CJK-строки: 0. Латиница подряд (>40, вне URL/кода): кандидатов нет.
- Уникальные URL: en 37, ru 38 (ru добавлен `https://github.com/Azure/co-op-translator`).
- Diff URL доступен по запросу скрипта compare_pair.sh.

## Трудные места

- id: NM-01 | ожидание: не-перевод | описание: **Series / Series** — собственное имя класса pandas. Контекст 10-en L29: «These are sequences of values, much like a list or numpy array»; 10-ru L29: «Сериалы — это последовательности значений». В коде: `pd.Series(...)` встречается повсеместно. Ru сохраняет латиницу в коде: L82 `total_items+additional_items`, L93 `series`.
- id: NM-02 | ожидание: перевод | описание: **DataFrame / DataFrame** — аналогично. 10-en L31: «Tabular Data and Dataframes»; L36: «manipulate so-called Dataframes»; L91: «A DataFrame is essentially a collection of series...». В ru: L31 «Табличные данные и DataFrame», L36 «так называемыми DataFrame», L93 «DataFrame — по сути коллекция series».
- id: NM-03 | ожидание: не-перевод | описание: **NaN / Not a Number** — технический термин IEEE. 10-en L82: «we would have received a lot of `NaN` (*Not a Number*) values»; 10-ru L82: «значений `NaN` (*Not a Number*)». Не переводится.
- id: NM-04 | ожидание: не-перевод | описание: **np.random.randint** — функция numpy. 10-en L66: `items_sold = pd.Series(np.random.randint(25,50,size=len(idx)),index=idx)`. Параметр `size=len(idx)` — не переводится.
- id: NM-05 | ожидание: не-перевод | описание: **pd.date_range(...)** — вызов pandas. 10-en L65: `pd.date_range(start_date,end_date,freq="W")`. Параметр `freq="W"` — частота «еженедельно», не переводится.
- id: NM-06 | ожидание: не-перевод | описание: **resample("1M")** — метод pandas TimeSeries. 10-en L86: `monthly = total_items.resample("1M").mean()`. Строка `"1M"` — агрегация по месяцам.
- id: NM-07 | ожидание: не-перевод | описание: **apply**, **groupby**, **aggre-gate** — методы pandas. 10-en L180: `df.groupby(by='LenB')[['A','DivA']].mean()`; L172: `len(df['B'])`; L140: `df['B'].apply(lambda x : len(x))`. В ru сохранены латиницы: `apply`, `groupby`, `mean()`.
- id: NM-08 | ожидание: не-перевод | описание: **fill_value** — параметр pandas `.add()`. 10-en L82: «we need to specify `fill_value` parameter during addition».
- id: NM-09 | ожидание: не-перевод | описание: **file.csv** — пример имени файла CSV. 10-en L132: `df = pd.read_csv('file.csv')`.
- id: NM-10 | ожидание: перевод | описание: **COVID-19 / CORD-19** — названия датасетов и болезни. 10-en L154: «modelling the spread of a COVID-19 pandemic»; L183: «CORD-19 Dataset». Ru: L154 «пандемии кovid-19», L183 «CORD-19 Dataset».
- id: NM-11 | ожидание: перевод | описание: **Custom Vision**, **computer vision** — названия сервисов Azure Cognitive Services, ссылки на azure.microsoft.com с UTM-маркерами.
- id: NM-12 | ожидание: не-перевод | описание: **Jupyter Notebook** — название среды, не переводится (en L135: «from Jupyter Notebook»).
- id: NM-13 | ожидание: перевод | описание: **JSON** — формат данных, упоминается как тип файла.
- id: NM-14 | ожидание: перевод | описание: **Azure SDK / Python SDK** — облачные сервисы, L243-249.
- id: NM-15 | ожидание: перевод | описание: **Image Classification**, **Object Detection** — названия задач ML, L245-246.
- id: NM-16 | ожидание: не-перевод | описание: **transliteration**: имена собственные `Nitya` → `Нитъя` (в sketchnote attribution), `sketchthedocs.dev`, URL сохраняются.
- id: NM-17 | ожидание: не-перевод | описание: **Имена переменных кода**: `start_date`, `end_date`, `freq`, `idx`, `items_sold`, `additional_items`, `total_items`, `monthly`, `a`, `b`, `df`, `DivA`, `LenB`, `x`, `y` — всё в коде сохраняется.

## Что должен сохранить перевод

```invariants
https://docs.microsoft.com/samples/azure-samples/cognitive-services-python-sdk-samples/cognitive-services-python-sdk-samples/?WT.mc_id=academic-77958-bethanycheum
https://docs.microsoft.com/azure/cognitive-services/text-analytics/how-tos/text-analytics-for-health/?WT.mc_id=academic-77958-bethanycheum
https://azure.microsoft.com/services/cognitive-services/custom-vision-service/?WT.mc_id=academic-77958-bethanycheum
https://azure.microsoft.com/services/cognitive-services/computer-vision/?WT.mc_id=academic-77958-bethanycheum
https://docs.microsoft.com/azure/machine-learning/concept-automated-ml/?WT.mc_id=academic-77958-bethanycheum
https://docs.microsoft.com/en-us/learn/paths/python-first-steps/?WT.mc_id=academic-77958-bethanycheum
https://azure.microsoft.com/services/cognitive-services/face/?WT.mc_id=academic-77958-bethanycheum
https://soshnikov.com/science/analyzing-medical-papers-with-azure-and-text-analytics-for-health/
https://docs.microsoft.com/learn/paths/python-first-steps/?WT.mc_id=academic-77958-bethanycheum
https://www.kaggle.com/allen-institute-for-ai/CORD-19-research-challenge?select=metadata.csv
https://ai2-semanticscholar-cord-19.s3-us-west-2.amazonaws.com/historical_releases.html
https://pandas.pydata.org/pandas-docs/stable/user_guide/visualization.html
https://soshnikov.com/azure/how-to-learn-data-science-without-coding/
https://soshnikov.com/education/how-to-execute-notebooks-from-github/
https://pandas.pydata.org/pandas-docs/stable/user_guide/10min.html
http://learn.microsoft.com/?WT.mc_id=academic-77958-bethanycheum
https://ff-quizzes.netlify.app/en/ds/quiz/12
https://ff-quizzes.netlify.app/en/ds/quiz/13
https://github.com/CloudAdvocacy/FaceStudies
https://www.amazon.com/gp/product/1491957662
https://github.com/CSSEGISandData/COVID-19
https://github.com/shwars/pycourse
df[(df['A']>5) & (df['A']<7)]
https://youtu.be/dZjWOGbsN4Y
total_items+additional_items
df[df['A']>5 and df['A']<7]
https://stackoverflow.com/
https://www.r-project.org/
notebook-covidspread.ipynb
https://sketchthedocs.dev
https://twitter.com/nitya
https://systems.jhu.edu/
https://matplotlib.org/
https://www.python.org/
https://julialang.org/
https://www.scipy.org/
notebook-papers.ipynb
http://soshnikov.com
https://numpy.org/
https://jhu.edu/
CORD-19 Dataset
notebook.ipynb
df[['B','A']]
df[df['A']>5]
Jan 1, 2020
'file.csv'
fill_value
df.head()
df['A']<5
freq="W"
'Count'
'DivA'
'LenB'
'Mean'
pyplot
False
kind=
True
NaN
.T
```
