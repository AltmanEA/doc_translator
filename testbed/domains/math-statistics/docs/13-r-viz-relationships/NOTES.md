# NOTES — Визуализация связей: всё о мёде (R) / Visualizing Relationships: All About Honey 🍯

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://raw.githubusercontent.com/microsoft/Data-Science-For-Beginners/4d2ac427ad6f022e73a75c4f46a28bbb7978ec3f/3-Data-Visualization/R/12-visualization-relationships/README.md> | Microsoft, Data-Science-For-Beginners (R-раздел) | MIT (<https://github.com/microsoft/Data-Science-For-Beginners/blob/main/LICENSE>) | 2026-11-25 |
| ru | <https://raw.githubusercontent.com/microsoft/Data-Science-For-Beginners/4d2ac427ad6f022e73a75c4f46a28bbb7978ec3f/translations/ru/3-Data-Visualization/R/12-visualization-relationships/README.md> | Microsoft, Data-Science-For-Beginners (официальный перевод сообщества, R-версия) | MIT | 2026-11-25 |

SHA main: `4d2ac427ad6f022e73a75c4f46a28bbb7978ec3f` (Lee Stott, 2026-07-17). Оба файла — побайтовые копии источников на закреплённой ревизии SHA (проверено `diff`, пусто; `check_pair.sh`: added=0, verdict OK для обеих версий). Способ передачи: raw-побайтово.

**Примечание.** Этот файл является R-аналогом Python-пары 12-viz-relationships. Путь в репозитории отличается: `3-Data-Visualization/R/12-visualization-relationships/README.md` (префикс `R/`). Различия между парами 12 и 13:
- Библиотека визуализации: seaborn/matplotlib (en) vs ggplot2/base R (R-версия).
- Quiz URL: `ff-quizzes.netlify.app/en/ds/quiz/22` (12) vs `purple-hill-04aebfb03.1.azurestaticapps.net/quiz/22` (13).

## Совпадение пар

**Результат `bash compare_pair.sh /home/pn/projects/doc_translator/testbed/domains/math-statistics/docs/13-r-viz-relationships`:**

- Размеры: en 10275 байт, 166 строк, слов~1598 / ru 16613 байт, 167 строк, слов~1506
- Заголовки en vs ru (по порядку): en 10, ru 10 — все пары совпадают по содержанию:
  - `# Visualizing Relationships: All About Honey 🍯` ↔ `# Визуализация связей: всё о мёде 🍯`
  - `## [Pre-lecture quiz](https://purple-hill-04aebfb03.1.azurestaticapps.net/quiz/22)` ↔ `## [Тест перед лекцией](https://purple-hill-04aebfb03.1.azurestaticapps.net/quiz/22)`
  - `## Scatterplots` ↔ `## Точечные графики`
  - `## Line charts` ↔ `## Линейные графики`
  - `## Facet grids` ↔ `## Сетки фасетов`
  - `## Dual-line Plots` ↔ `## Двухлинейные графики`
  - `## 🚀 Challenge` ↔ `## 🚀 Задание`
  - `## [Post-lecture quiz](https://purple-hill-04aebfb03.1.azurestaticapps.net/quiz/23)` ↔ `## [Тест после лекции](https://purple-hill-04aebfb03.1.azurestaticapps.net/quiz/23)`
  - `## Review & Self Study` ↔ `## Обзор и самостоятельное изучение`
  - `## Assignment` ↔ `## Задание`
- Код-блоки: en fenced 16, ru fenced 16.
- Условия фреймворка (HF-style): 0/0.
- Идентичные строки: 115 из 117 строк ru дословно совпадают с en.
- CJK-строки: 0. Латиница подряд (>40, вне URL/кода): кандидатов нет.
- Уникальные URL: en 10, ru 11 (ru добавлен `https://github.com/Azure/co-op-translator`).
- Diff URL доступен по запросу скрипта compare_pair.sh.

## Трудные места

- id: NM-01 | ожидание: не-перевод | описание: **ggplot2 / ggplot() / geom_point() / qplot()** — основная библиотека графического пакета Tidyverse. L15: «you can use ggplot2, which you have used before... Particularly interesting is the use of ggplot2's `geom_point`and `qplot` function». В коде L43: `ggplot(honey, aes(x = priceperlb, y = state)) + geom_point(colour = "blue")`. `ggplot()` — конструктор, `aes()` — aesthetic mapping, `geom_` — геометрические объекты, не переводятся.
- id: NM-02 | ожидание: не-перевод | описание: **aes() / aesthetic mapping** — функция назначения переменных к визуальным свойствам графиков. L53: `aes(x = priceperlb, y = state, color=year)`, L83: `aes(size = year)`, L126: `aes(x=yieldpercol, y = numcol,group = 1)`. Параметр `color=year` привязывает цвет точки к году. Не переводится.
- id: NM-03 | ожидание: не-перевод | описание: **scale_color_gradientn / scale_size_continuous** — функции масштабирования цветов/размеров в ggplot2. L50: `scale_color_gradientn(colours = colorspace::heat_hcl(7))`, L84: `scale_size_continuous(range = c(0.25, 3))`. `colorspace::heat_hcl(7)` — вызов другой R-библиотеки.
- id: NM-04 | ожидание: не-перевод | описание: **facet_wrap / facet_grid** — фасетирование в ggplot2. L123: «facet_wrap as recommended by ggplot2's documentation», L127: `facet_wrap(vars(year))`. Это эквивалент facet grid из Python-пары 12, но через `facet_wrap()` вместо параметра `col=` seaborn.
- id: NM-05 | ожидание: не-перевод | описание: **qplot() / quick plot** — быстрый интерфейс ggplot2. L99: `qplot(honey$year,honey$priceperlb, geom='smooth', span =0.5, xlab = "year",ylab = "priceperlb")`. Параметры: `geom='smooth'` — линия регрессии, `span=0.5` — параметр сглаживания.loess. L108: аналогично для `totalprod`.
- id: NM-06 | ожидание: не-перевод | описание: **par() / par(mar=..., new=TRUE)** — параметры базовой графики R. L141-143: `par(mar = c(5, 4, 4, 4) + 0.3)`, `par(new = TRUE)`. `mar` — margin (поля графика), `new=TRUE` — рисовать поверх существующего графика.
- id: NM-07 | ожидание: не-перевод | описание: **plot() / pch / col / type / axes / side / mtext / axis / pretty / range / y2** — базовая графика R. L142: `plot(honey$year, honey$numcol, pch = 16, col = 2, type="l")`, L146: `axis(side = 4, at = pretty(range(y2)))`, L147: `mtext("colony yield", side = 4, line = 3)`. `pch = 16` — символ (точка), `col = 2` — красный, `type="l"` — линия, `side = 4` — правая ось.
- id: NM-08 | ожидание: не-перевод | описание: **geom_line()** — линейный слой ggplot2. L127: `geom_line()`.
- id: NM-09 | ожидание: не-перевод | описание: **Honey CSV columns** — те же столбцы, что в Python-паре: `state`, `numcol`, `yieldpercol`, `totalprod`, `stocks`, `priceperlb`, `prodvalue`, `year`. В R код обращается `$` нотацией: `honey$year`, `honey$priceperlb`, `honey$numcol`, `honey$totalprod`, `honey$yieldpercol` (L99, L108, L142, L144).
- id: NM-10 | ожидание: перевод | описание: **CCD / Colony Collapse Disorder** — та же экологическая аббревиатура, L11.
- id: NM-11 | ожидание: перевод | описание: **USDA** — United States Department of Agriculture, L7.
- id: NM-12 | ожидание: не-перевод | описание: **colors / col / colour spelling** — британская орфографическая традиция R: `colour = "blue"` (L44), `scale_colour_gradientn` (L50 ссылочный текст). Не путать с американским `color`.
- id: NM-13 | ожидание: не-перевод | описание: **dataframe columns / названия переменных** — как имена столбцов CSV, не переводятся: `"year"`, `"priceperlb"`, `"totalprod"`, `"colony yield"` (label оси, L147), `"year"` (x-label, L99).
- id: NM-14 | ожидание: перевод | описание: **datset size**: «about 600 items» (L9), годы 1998–2012.
- id: NM-15 | ожидание: перевод | описание: **supply and demand** — экономический термин, L90.
- id: NM-16 | ожидание: не-перевод | описание: **colors / colours spelling** — L50: RDocumentation ссылка `scale_colour_gradientn` (British spelling).
- id: NM-17 | ожидание: не-перевод | описание: **CSS hex color code in scale function** — нет, в данном случае используется `heat_hcl(7)` от библиотеки colorspace.
- id: NM-18 | ожидание: не-перевод | описание: **path**: `../../data/honey.csv` (L24).
- id: NM-19 | ожидание: перевод | описание: **assignment.md** — L166.
- id: NM-20 | ожидание: не-перевод | описание: **image files**: те же изображения, что у Python-пары: `images/scatter1.png` ... `images/dual-line.png`. Однако sketchnote path отличается: `../../../sketchnotes/12-Visualizing-Relationships.png` (R-версия, глубже в директории) vs `../../sketchnotes/12-Visualizing-Relationships.png` (Python-версия).
- id: NM-21 | ожидание: не-перевод | описание: **URLs**: `purple-hill-04aebfb03.1.azurestaticapps.net/quiz/22`, `ggplot2.tidyverse.org/`, `rdocumentation.org/packages/ggplot2/versions/0.9.1/topics/scale_colour_gradientn`, `ff-quizzes.netlify.app` (нет в R версии).
- id: NM-22 | ожидание: перевод | описание: **🐝**, ❤️ — эмодзи (L11, L155).

## Что должен сохранить перевод

```invariants
https://www.rdocumentation.org/packages/ggplot2/versions/0.9.1/topics/scale_colour_gradientn
https://ggplot2.tidyverse.org/reference/geom_path.html#:~:text=geom_line(
https://purple-hill-04aebfb03.1.azurestaticapps.net/quiz/22
https://purple-hill-04aebfb03.1.azurestaticapps.net/quiz/23
https://ggplot2.tidyverse.org/reference/facet_wrap.html
../../../sketchnotes/12-Visualizing-Relationships.png
https://www.nass.usda.gov/About_NASS/index.php
http://npic.orst.edu/envir/ccd.html
https://sketchthedocs.dev
https://twitter.com/nitya
mar = c(5, 4, 4, 4) + 0.3
colorspace::heat_hcl(7)
facet_wrap(vars(year))
../../data/honey.csv
range = c(0.25, 3)
honey$yieldpercol
honey$priceperlb
honey$totalprod
"colony yield"
"priceperlb"
geom_point()
honey$numcol
geom_line()
head(honey)
honey$year
pch = 16
pch = 17
col = 2
col = 3
"blue"
"year"
"l"
```
