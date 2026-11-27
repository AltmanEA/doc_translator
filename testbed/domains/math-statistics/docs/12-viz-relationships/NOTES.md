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

- id: NM-01 | ожидание: перевод | описание: **correlation / корреляция** — 12-en L89: «discover a correlation between some of the variables»; L137: «finding a correlation between these two variables». Контекст визуализации связей, не формальный статистический коэффициент Пирсона.
- id: NM-02 | ожидание: не-перевод | описание: **scatterplot / диаграмма рассеяния** — 12-en L17: «Use a scatterplot to show how the price of honey has evolved». Код L44: `sns.relplot(x="priceperlb", y="state", ...)`. Функция `relplot()` seaborn создаёт diagram рассеяния при kind=default или linechart при kind="line".
- id: NM-03 | ожидание: не-перевод | описание: **line chart / линейный график** — 12-en L91: «Let's explore some line charts». Код L96: `sns.relplot(x="year", y="priceperlb", kind="line", data=honey)`. Параметр `kind="line"` не переводится.
- id: NM-04 | ожидание: не-перевод | описание: **facet grid / сетка фасетов** — 12-en L118: «Facet grids». Seaborn метод через параметр `col="year", col_wrap=3` (L128-L129). Не путать с ggplot2 facet_ в R-паре 13.
- id: NM-05 | ожидание: не-перевод | описание: **Dual-line Plots / Двухлинейные графики** — 12-en L139: «superimposing two lineplots on top of each other, using Seaborn's 'despine'... using `ax.twinx`». Функция `ax.twinx()` matplotlib позволяет две оси Y. Код L151: `ax2 = ax.twinx()`. `twinx()` — имя метода, не переводится.
- id: NM-06 | ожидание: не-перевод | описание: **hue parameter / цветовая палитра** — 12-en L53: `hue="year", palette="YlOrBr"`. Параметр `hue` группирует точки по цвету, `palette="YlOrBr"` — палитра Yellow-Orange-Brown, не переводится.
- id: NM-07 | ожидание: не-перевод | описание: **size parameter** — 12-en L81: `size="year"`. Размер точек зависит от года. Параметр не переводится.
- id: NM-08 | ожидание: не-перевод | описание: **ci parameter (confidence interval)** — 12-en L102: «the multiple measurements at each x value by plotting the mean and the 95% confidence interval around the mean... disabled by adding `ci=None`». Параметр `ci` seaborn, не переводится.
- id: NM-09 | ожидание: не-перевод | описание: **dataframe columns / столбцы CSV** — 12-en L32: `state`, `numcol`, `yieldpercol`, `totalprod`, `stocks`, `priceperlb`, `prodvalue`, `year`. Все имена столбцов сохраняются в коде как строковые аргументы.
- id: NM-10 | ожидание: не-перевод | описание: **CCD / Colony Collapse Disorder** — 12-en L11: «the devastating 'CCD' or 'Colony Collapse Disorder' first seen in 2006». Аббревиатура термина экологии пчеловодства, не переводится в коде.
- id: NM-11 | ожидание: не-перевод | описание: **USDA** — United States Department of Agriculture, 12-en L7. Аббревиатура агентства, не переводится.
- id: NM-12 | ожидание: перевод | описание: **datset size** — 12-en L9: «about 600 items» (600 записей). Годовой диапазон 1998–2012 (L9).
- id: NM-13 | ожидание: не-перевод | описание: **states abbreviations** — AZ (Arizona), AL, AR, CA, CO — в таблицах данных L34-38, L59-75. Двузначные коды штатов США, не переводятся.
- id: NM-14 | ожидание: перевод | описание: **supply and demand** — 12-en L87: «a simple case of supply and demand?». Экономический термин, в контексте вопроса о ценах на мёд.
- id: NM-15 | ожидание: перевод | описание: **colorblind users** — 12-en L78: «For colorblind users, this might be a better option». Доступность графика.
- id: NM-16 | ожидание: не-перевод | описание: **legend=False** — параметр `lineplot()`, L146, L153. Отключение отображения легенды.
- id: NM-17 | ожидание: не-перевод | описание: **🐝**, ❤️ — эмодзи пчелы и сердца (L11, L164). Не переводятся.
- id: NM-18 | ожидание: перевод | описание: **Go, bees, go!** — 12-en L162. Шутливый финальный комментарий урока.
- id: NM-19 | ожидание: не-перевод | описание: **path**: `../../data/honey.csv` (L27).
- id: NM-20 | ожидание: перевод | описание: **assignment.md** — ссылка на задание (L176).
- id: NM-21 | ожидание: не-перевод | описание: **image files**: `images/scatter1.png`, `images/scatter2.png`, `images/scatter3.png`, `images/line1.png`, `images/line2.png`, `images/facet.png`, `images/dual-line.png`.
- id: NM-22 | ожидание: не-перевод | описание: **URL**: `seaborn.pydata.org/tutorial/relational.html`, `seaborn.pydata.org/generated/seaborn.FacetGrid.html`, `matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.twinx.html`, `nass.usda.gov`, `npic.orst.edu/envir/ccd.html`, `ff-quizzes.netlify.app/en/ds/quiz/22`, `WT.mc_id=` маркеры.

## Что должен сохранить перевод

```invariants
https://seaborn.pydata.org/generated/seaborn.FacetGrid.html?highlight=facetgrid#seaborn.FacetGrid
https://seaborn.pydata.org/tutorial/relational.html?highlight=relationships
https://matplotlib.org/stable/api/_as_gen/matplotlib.axes.Axes.twinx.html
https://seaborn.pydata.org/generated/seaborn.lineplot.html
https://seaborn.pydata.org/tutorial/color_palettes.html
https://www.nass.usda.gov/About_NASS/index.php
https://ff-quizzes.netlify.app/en/ds/quiz/22
https://ff-quizzes.netlify.app/en/ds/quiz/23
http://npic.orst.edu/envir/ccd.html
pd.read_csv('../../data/honey.csv')
https://sketchthedocs.dev
https://twitter.com/nitya
sns.despine(right=False)
palette="YlOrBr"
figsize=(12,6)
"yieldpercol"
sns.despine()
"priceperlb"
honey.head()
legend=False
kind="line"
ax.twinx()
col_wrap=3
aspect=.5
color="r"
height=15
"numcol"
"state"
ci=None
"year"
ax=ax2
label
hue
```
