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

1. **Series / Series** — собственное имя класса pandas. Контекст 10-en L29: «These are sequences of values, much like a list or numpy array»; 10-ru L29: «Сериалы — это последовательности значений». В коде: `pd.Series(...)` встречается повсеместно. Ru сохраняет латиницу в коде: L82 `total_items+additional_items`, L93 `series`.
2. **DataFrame / DataFrame** — аналогично. 10-en L31: «Tabular Data and Dataframes»; L36: «manipulate so-called Dataframes»; L91: «A DataFrame is essentially a collection of series...». В ru: L31 «Табличные данные и DataFrame», L36 «так называемыми DataFrame», L93 «DataFrame — по сути коллекция series».
3. **NaN / Not a Number** — технический термин IEEE. 10-en L82: «we would have received a lot of `NaN` (*Not a Number*) values»; 10-ru L82: «значений `NaN` (*Not a Number*)». Не переводится.
4. **np.random.randint** — функция numpy. 10-en L66: `items_sold = pd.Series(np.random.randint(25,50,size=len(idx)),index=idx)`. Параметр `size=len(idx)` — не переводится.
5. **pd.date_range(...)** — вызов pandas. 10-en L65: `pd.date_range(start_date,end_date,freq="W")`. Параметр `freq="W"` — частота «еженедельно», не переводится.
6. **resample("1M")** — метод pandas TimeSeries. 10-en L86: `monthly = total_items.resample("1M").mean()`. Строка `"1M"` — агрегация по месяцам.
7. **apply**, **groupby**, **aggre-gate** — методы pandas. 10-en L180: `df.groupby(by='LenB')[['A','DivA']].mean()`; L172: `len(df['B'])`; L140: `df['B'].apply(lambda x : len(x))`. В ru сохранены латиницы: `apply`, `groupby`, `mean()`.
8. **fill_value** — параметр pandas `.add()`. 10-en L82: «we need to specify `fill_value` parameter during addition».
9. **file.csv** — пример имени файла CSV. 10-en L132: `df = pd.read_csv('file.csv')`.
10. **COVID-19 / CORD-19** — названия датасетов и болезни. 10-en L154: «modelling the spread of a COVID-19 pandemic»; L183: «CORD-19 Dataset». Ru: L154 «пандемии кovid-19», L183 «CORD-19 Dataset».
11. **Custom Vision**, **computer vision** — названия сервисов Azure Cognitive Services, ссылки на azure.microsoft.com с UTM-маркерами.
12. **Jupyter Notebook** — название среды, не переводится (en L135: «from Jupyter Notebook»).
13. **JSON** — формат данных, упоминается как тип файла.
14. **Azure SDK / Python SDK** — облачные сервисы, L243-249.
15. **Image Classification**, **Object Detection** — названия задач ML, L245-246.
16. **transliteration**: имена собственные `Nitya` → `Нитъя` (в sketchnote attribution), `sketchthedocs.dev`, URL сохраняются.
17. **Имена переменных кода**: `start_date`, `end_date`, `freq`, `idx`, `items_sold`, `additional_items`, `total_items`, `monthly`, `a`, `b`, `df`, `DivA`, `LenB`, `x`, `y` — всё в коде сохраняется.

## Что должен сохранить перевод

- Все имена классов и методов pandas: `pd.Series()`, `pd.DataFrame()`, `pd.read_csv()`, `pd.date_range()`, `.head()`, `.info()`, `.isna()`, `.fillna()`, `.dropna()`, `.value_counts()`, `.apply()`, `.map()`, `.rename()`, `.reset_index()`, `.sort_values()`, `.astype()`, `.to_datetime()`, `.resample()`, `.groupby()`, `.merge()`, `.concat()`, `.aggregate()`, `.iloc[]`.
- Методы add/correction: `.add(fill_value=...)`.
- Константы numpy: `np.nan`, `np.random.randint()`, `np.array()`, `np.random.randn(100)`.
- Библиотеки визуализации: `matplotlib`, `pyplot`, `plt.plot()`, `plt.scatter()`, `plt.hist()`, `plt.show()`, `seaborn`, `sns.kdeplot()`, `sns.scatterplot()`.
- Ключевые даты: `Jan 1, 2020` → дата начала временного ряда (L64-L65).
- Строковые параметры: `freq="W"`, `freq="1M"`, `'file.csv'`, `'A'`, `'B'`, `'DivA'`, `'LenB'`, `'Count'`, `'Mean'`.
- Форматированные строки f-string: `f"{len(idx)}"`, `f"{total_items.iloc[0]}"`, `f"A values > 5: {count}"`.
- Имена файлов блокнотов: `notebook.ipynb`, `notebook-covidspread.ipynb`, `notebook-papers.ipynb`.
- URLs: `ff-quizzes.netlify.app`, `stackoverflow.com`, `kaggle.com/allen-institute-for-ai/CORD-19-research-challenge`, `ai2-semanticscholar-cord-19.s3-us-west-2.amazonaws.com`, `systems.jhu.edu`, `jhu.edu`, `azure.microsoft.com/services/...`, `docs.microsoft.com/`, `WT.mc_id=academic-*` маркеры.
- Эмодзи: 🚀 (challenge headers), 🐝 (bee emoji in honey context), 💡 (tip boxes).
- Названия датасетов: `Iris dataset`, `COVID-19`, `CORD-19 Dataset`, `COVID papers`.
