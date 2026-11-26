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

1. **ggplot2 / ggplot() / geom_point() / qplot()** — основная библиотека графического пакета Tidyverse. L15: «you can use ggplot2, which you have used before... Particularly interesting is the use of ggplot2's `geom_point`and `qplot` function». В коде L43: `ggplot(honey, aes(x = priceperlb, y = state)) + geom_point(colour = "blue")`. `ggplot()` — конструктор, `aes()` — aesthetic mapping, `geom_` — геометрические объекты, не переводятся.
2. **aes() / aesthetic mapping** — функция назначения переменных к визуальным свойствам графиков. L53: `aes(x = priceperlb, y = state, color=year)`, L83: `aes(size = year)`, L126: `aes(x=yieldpercol, y = numcol,group = 1)`. Параметр `color=year` привязывает цвет точки к году. Не переводится.
3. **scale_color_gradientn / scale_size_continuous** — функции масштабирования цветов/размеров в ggplot2. L50: `scale_color_gradientn(colours = colorspace::heat_hcl(7))`, L84: `scale_size_continuous(range = c(0.25, 3))`. `colorspace::heat_hcl(7)` — вызов другой R-библиотеки.
4. **facet_wrap / facet_grid** — фасетирование в ggplot2. L123: «facet_wrap as recommended by ggplot2's documentation», L127: `facet_wrap(vars(year))`. Это эквивалент facet grid из Python-пары 12, но через `facet_wrap()` вместо параметра `col=` seaborn.
5. **qplot() / quick plot** — быстрый интерфейс ggplot2. L99: `qplot(honey$year,honey$priceperlb, geom='smooth', span =0.5, xlab = "year",ylab = "priceperlb")`. Параметры: `geom='smooth'` — линия регрессии, `span=0.5` — параметр сглаживания.loess. L108: аналогично для `totalprod`.
6. **par() / par(mar=..., new=TRUE)** — параметры базовой графики R. L141-143: `par(mar = c(5, 4, 4, 4) + 0.3)`, `par(new = TRUE)`. `mar` — margin (поля графика), `new=TRUE` — рисовать поверх существующего графика.
7. **plot() / pch / col / type / axes / side / mtext / axis / pretty / range / y2** — базовая графика R. L142: `plot(honey$year, honey$numcol, pch = 16, col = 2, type="l")`, L146: `axis(side = 4, at = pretty(range(y2)))`, L147: `mtext("colony yield", side = 4, line = 3)`. `pch = 16` — символ (точка), `col = 2` — красный, `type="l"` — линия, `side = 4` — правая ось.
8. **geom_line()** — линейный слой ggplot2. L127: `geom_line()`.
9. **Honey CSV columns** — те же столбцы, что в Python-паре: `state`, `numcol`, `yieldpercol`, `totalprod`, `stocks`, `priceperlb`, `prodvalue`, `year`. В R код обращается `$` нотацией: `honey$year`, `honey$priceperlb`, `honey$numcol`, `honey$totalprod`, `honey$yieldpercol` (L99, L108, L142, L144).
10. **CCD / Colony Collapse Disorder** — та же экологическая аббревиатура, L11.
11. **USDA** — United States Department of Agriculture, L7.
12. **colors / col / colour spelling** — британская орфографическая традиция R: `colour = "blue"` (L44), `scale_colour_gradientn` (L50 ссылочный текст). Не путать с американским `color`.
13. **dataframe columns / названия переменных** — как имена столбцов CSV, не переводятся: `"year"`, `"priceperlb"`, `"totalprod"`, `"colony yield"` (label оси, L147), `"year"` (x-label, L99).
14. **datset size**: «about 600 items» (L9), годы 1998–2012.
15. **supply and demand** — экономический термин, L90.
16. **colors / colours spelling** — L50: RDocumentation ссылка `scale_colour_gradientn` (British spelling).
17. **CSS hex color code in scale function** — нет, в данном случае используется `heat_hcl(7)` от библиотеки colorspace.
18. **path**: `../../data/honey.csv` (L24).
19. **assignment.md** — L166.
20. **image files**: те же изображения, что у Python-пары: `images/scatter1.png` ... `images/dual-line.png`. Однако sketchnote path отличается: `../../../sketchnotes/12-Visualizing-Relationships.png` (R-версия, глубже в директории) vs `../../sketchnotes/12-Visualizing-Relationships.png` (Python-версия).
21. **URLs**: `purple-hill-04aebfb03.1.azurestaticapps.net/quiz/22`, `ggplot2.tidyverse.org/`, `rdocumentation.org/packages/ggplot2/versions/0.9.1/topics/scale_colour_gradientn`, `ff-quizzes.netlify.app` (нет в R версии).
22. **🐝**, ❤️ — эмодзи (L11, L155).

## Что должен сохранить перевод

- Все вызовы ggplot2: `ggplot(honey, aes(...))`, `geom_point()`, `geom_line()`, `scale_color_gradientn()`, `scale_colour_gradientn()`, `scale_size_continuous()`, `facet_wrap(vars(year))`.
- Все вызовы base R: `read.csv(' ../../data/honey.csv')`, `head(honey)`, `plot()`, `axis()`, `mtext()`, `par(mar=...)`, `par(new=TRUE)`, `pretty()`.
- Все вызовы qplot: `qplot(honey$year, honey$priceperlb, geom='smooth', span=0.5, xlab="year", ylab="priceperlb")`.
- Строковые параметры аesthetic: `"priceperlb"`, `"state"`, `"year"`, `"yieldpercol"`, `"numcol"`, `"colony yield"`, `"blue"`, `"smooth"`, `"l"`.
- Номера символов/цветов: `pch = 16`, `pch = 17`, `col = 2`, `col = 3`.
- Массивы параметров маржины: `mar = c(5, 4, 4, 4) + 0.3`.
- Границы размеров: `range = c(0.25, 3)`.
- Формула colorspace: `colorspace::heat_hcl(7)`.
- Имя датафрейма R: `honey` (повсеместно через `$`-доступ: `honey$year`, `honey$priceperlb`, `honey$numcol`, `honey$totalprod`, `honey$yieldpercol`).
- Пути к изображениям: `images/scatter1.png` ... `images/dual-line.png`.
- CSV path: `../../data/honey.csv`.
- Sketchnot path: `../../../sketchnotes/12-Visualizing-Relationships.png` (ключевое отличие от Python-пары).
- URLs: `purple-hill-04aebfb03.1.azurestaticapps.net`, `ggplot2.tidyverse.org/reference/facet_wrap.html`, `rdocumentation.org`, `nass.usda.gov`, `npic.orst.edu`, `co-op-translator`.
- Эмодзи: 🍯, 🐝, ❤️, 🚀, ✅.
- Аббревиатуры: CCD, USDA.
- Опечатка исходного кода L15: `` `geom_point`and `` (отсутствие пробела перед `and`) — сохраняется без исправления.
