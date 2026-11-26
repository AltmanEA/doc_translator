# NOTES — Визуализация связей: всё о мёде (Python) / Visualizing Relationships: All About Honey 🍯

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://raw.githubusercontent.com/microsoft/Data-Science-For-Beginners/4d2ac427ad6f022e73a75c4f46a28bbb7978ec3f/3-Data-Visualization/12-visualization-relationships/README.md> | Microsoft, Data-Science-For-Beginners | MIT (<https://github.com/microsoft/Data-Science-For-Beginners/blob/main/LICENSE>) | 2026-11-25 |
| ru | <https://raw.githubusercontent.com/microsoft/Data-Science-For-Beginners/4d2ac427ad6f022e73a75c4f46a28bbb7978ec3f/translations/ru/3-Data-Visualization/12-visualization-relationships/README.md> | Microsoft, Data-Science-For-Beginners (официальный перевод сообщества) | MIT | 2026-11-25 |

SHA main: `4d2ac427ad6f022e73a75c4f46a28bbb7978ec3f` (Lee Stott, 2026-07-17). Оба файла — побайтовые копии источников на закреплённой ревизии SHA (проверено `diff`, пусто; `check_pair.sh`: added=0, verdict OK для обеих версий). Способ передачи: raw-побайтово.

## Совпадение пар

**Результат `bash compare_pair.sh /home/pn/projects/doc_translator/testbed/domains/math-statistics/docs/12-viz-relationships`:**

- Размеры: en 10669 байт, 176 строк, слов~1605 / ru 17209 байт, 179 строк, слов~1505
- Заголовки en vs ru (по порядку): en 10, ru 10 — все пары совпадают по содержанию:
  - `# Visualizing Relationships: All About Honey 🍯` ↔ `# Визуализация связей: всё о мёде 🍯`
  - `## [Pre-lecture quiz](https://ff-quizzes.netlify.app/en/ds/quiz/22)` ↔ `## [Тест перед лекцией](https://ff-quizzes.netlify.app/en/ds/quiz/22)`
  - `## Scatterplots` ↔ `## Диаграммы рассеяния`
  - `## Line charts` ↔ `## Линейные графики`
  - `## Facet grids` ↔ `## Сетки фасетов`
  - `## Dual-line Plots` ↔ `## Двухлинейные графики`
  - `## 🚀 Challenge` ↔ `## 🚀 Задание`
  - `## [Post-lecture quiz](https://ff-quizzes.netlify.app/en/ds/quiz/23)` ↔ `## [Тест после лекции](https://ff-quizzes.netlify.app/en/ds/quiz/23)`
  - `## Review & Self Study` ↔ `## Обзор и самостоятельное изучение`
  - `## Assignment` ↔ `## Задание`
- Код-блоки: en fenced 16, ru fenced 16.
- Условия фреймворка (HF-style): 0/0.
- Идентичные строки: 126 из 125 строк ru дословно совпадают с en.
- CJK-строки: 0. Латиница подряд (>40, вне URL/кода): кандидатов нет.
- Уникальные URL: en 12, ru 13 (ru добавлен `https://github.com/Azure/co-op-translator`).
- Diff URL доступен по запросу скрипта compare_pair.sh.

## Трудные места

1. **correlation / корреляция** — 12-en L89: «discover a correlation between some of the variables»; L137: «finding a correlation between these two variables». Контекст визуализации связей, не формальный статистический коэффициент Пирсона.
2. **scatterplot / диаграмма рассеяния** — 12-en L17: «Use a scatterplot to show how the price of honey has evolved». Код L44: `sns.relplot(x="priceperlb", y="state", ...)`. Функция `relplot()` seaborn создаёт diagram рассеяния при kind=default или linechart при kind="line".
3. **line chart / линейный график** — 12-en L91: «Let's explore some line charts». Код L96: `sns.relplot(x="year", y="priceperlb", kind="line", data=honey)`. Параметр `kind="line"` не переводится.
4. **facet grid / сетка фасетов** — 12-en L118: «Facet grids». Seaborn метод через параметр `col="year", col_wrap=3` (L128-L129). Не путать с ggplot2 facet_ в R-паре 13.
5. **Dual-line Plots / Двухлинейные графики** — 12-en L139: «superimposing two lineplots on top of each other, using Seaborn's 'despine'... using `ax.twinx`». Функция `ax.twinx()` matplotlib позволяет две оси Y. Код L151: `ax2 = ax.twinx()`. `twinx()` — имя метода, не переводится.
6. **hue parameter / цветовая палитра** — 12-en L53: `hue="year", palette="YlOrBr"`. Параметр `hue` группирует точки по цвету, `palette="YlOrBr"` — палитра Yellow-Orange-Brown, не переводится.
7. **size parameter** — 12-en L81: `size="year"`. Размер точек зависит от года. Параметр не переводится.
8. **ci parameter (confidence interval)** — 12-en L102: «the multiple measurements at each x value by plotting the mean and the 95% confidence interval around the mean... disabled by adding `ci=None`». Параметр `ci` seaborn, не переводится.
9. **dataframe columns / столбцы CSV** — 12-en L32: `state`, `numcol`, `yieldpercol`, `totalprod`, `stocks`, `priceperlb`, `prodvalue`, `year`. Все имена столбцов сохраняются в коде как строковые аргументы.
10. **CCD / Colony Collapse Disorder** — 12-en L11: «the devastating 'CCD' or 'Colony Collapse Disorder' first seen in 2006». Аббревиатура термина экологии пчеловодства, не переводится в коде.
11. **USDA** — United States Department of Agriculture, 12-en L7. Аббревиатура агентства, не переводится.
12. **datset size** — 12-en L9: «about 600 items» (600 записей). Годовой диапазон 1998–2012 (L9).
13. **states abbreviations** — AZ (Arizona), AL, AR, CA, CO — в таблицах данных L34-38, L59-75. Двузначные коды штатов США, не переводятся.
14. **supply and demand** — 12-en L87: «a simple case of supply and demand?». Экономический термин, в контексте вопроса о ценах на мёд.
15. **colorblind users** — 12-en L78: «For colorblind users, this might be a better option». Доступность графика.
16. **legend=False** — параметр `lineplot()`, L146, L153. Отключение отображения легенды.
17. **🐝**, ❤️ — эмодзи пчелы и сердца (L11, L164). Не переводятся.
18. **Go, bees, go!** — 12-en L162. Шутливый финальный комментарий урока.
19. **path**: `../../data/honey.csv` (L27).
20. **assignment.md** — ссылка на задание (L176).
21. **image files**: `images/scatter1.png`, `images/scatter2.png`, `images/scatter3.png`, `images/line1.png`, `images/line2.png`, `images/facet.png`, `images/dual-line.png`.
22. **URL**: `seaborn.pydata.org/tutorial/relational.html`, `seaborn.pydata.org/generated/seaborn.FacetGrid.html`, `matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.twinx.html`, `nass.usda.gov`, `npic.orst.edu/envir/ccd.html`, `ff-quizzes.netlify.app/en/ds/quiz/22`, `WT.mc_id=` маркеры.

## Что должен сохранить перевод

- Все вызовы pandas: `pd.read_csv('../../data/honey.csv')`, `honey.head()`.
- Все вызовы seaborn: `sns.relplot()`, `sns.lineplot()`, `sns.despine()`. Параметры: `x`, `y`, `hue`, `size`, `palette="YlOrBr"`, `col`, `col_wrap=3`, `kind="line"`, `ci=None`, `height=15`, `aspect=.5`, `figsize=(12,6)`, `label`, `legend=False`, `ax=ax2`, `color="r"`.
- Все вызовы matplotlib: `plt.subplots()`, `ax.twinx()`, `plt.ylabel()`, `plt.title()`, `plt.figure.legend()`, `sns.despine(right=False)`.
- Строковые параметры/ключи: `"priceperlb"`, `"state"`, `"year"`, `"yieldpercol"`, `"numcol"`, `"Number of bee colonies"`, `"Yield per colony"`, `"# colonies"`, `"colony yield"`, `"Honey Production Year over Year"`.
- Имя таблицы honey: переменная `honey` (L27, повсеместно).
- Пути к изображениям: `images/scatter1.png` ... `images/dual-line.png`.
- CSV path: `../../data/honey.csv`.
- URLs: `ff-quizzes.netlify.app`, `seaborn.pydata.org`, `matplotlib.org`, `nass.usda.gov`, `npic.orst.edu`, `co-op-translator`.
- Эмодзи: 🍯, 🐝, ❤️, 🚀, ✅.
- Названия аббревиатур: CCD, USDA, YlOrBr.
