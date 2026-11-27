# NOTES — Визуализация распределений / Visualizing Distributions

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://raw.githubusercontent.com/microsoft/Data-Science-For-Beginners/4d2ac427ad6f022e73a75c4f46a28bbb7978ec3f/3-Data-Visualization/10-visualization-distributions/README.md> | Microsoft, Data-Science-For-Beginners | MIT (<https://github.com/microsoft/Data-Science-For-Beginners/blob/main/LICENSE>) | 2026-11-25 |
| ru | <https://raw.githubusercontent.com/microsoft/Data-Science-For-Beginners/4d2ac427ad6f022e73a75c4f46a28bbb7978ec3f/translations/ru/3-Data-Visualization/10-visualization-distributions/README.md> | Microsoft, Data-Science-For-Beginners (официальный перевод сообщества) | MIT | 2026-11-25 |

SHA main: `4d2ac427ad6f022e73a75c4f46a28bbb7978ec3f` (Lee Stott, 2026-07-17). Оба файла — побайтовые копии источников на закреплённой ревизии SHA (проверено `diff`, пусто; `check_pair.sh`: added=0, verdict OK для обеих версий). Способ передачи: raw-побайтово.

## Совпадение пар

**Результат `bash compare_pair.sh /home/pn/projects/doc_translator/testbed/domains/math-statistics/docs/11-viz-distributions`:**

- Размеры: en 11272 байт, 203 строк, слов~1489 / ru 18987 байт, 207 строк, слов~1397
- Заголовки en vs ru (по порядку): en 10, ru 10 — все пары совпадают по содержанию:
  - `# Visualizing Distributions` ↔ `# Визуализация распределений`
  - `## [Pre-lecture quiz](https://ff-quizzes.netlify.app/en/ds/quiz/18)` ↔ `## [Тест перед лекцией](https://ff-quizzes.netlify.app/en/ds/quiz/18)`
  - `## Explore the birds dataset` ↔ `## Исследование набора данных о птицах`
  - `## Working with histograms` ↔ `## Работа с гистограммами`
  - `## Explore the dataset for distributions using text data` ↔ `## Исследование набора данных для распределений с использованием текстовых данных`
  - `## Density plots` ↔ `## Плотностные графики`
  - `## 🚀 Challenge` ↔ `## 🚀 Задание`
  - `## [Post-lecture quiz](https://ff-quizzes.netlify.app/en/ds/quiz/19)` ↔ `## [Тест после лекции](https://ff-quizzes.netlify.app/en/ds/quiz/19)`
  - `## Review & Self Study` ↔ `## Обзор и самостоятельное изучение`
  - `## Assignment` ↔ `## Задание`
- Код-блоки: en fenced 24, ru fenced 24.
- Условия фреймворка (HF-style): 0/0.
- Идентичные строки: 139 из 145 строк ru дословно совпадают с en.
- CJK-строки: 0. Латиница подряд (>40, вне URL/кода): кандидатов нет.
- Уникальные URL: en 6, ru 7 (ru добавлен `https://github.com/Azure/co-op-translator`).
- Diff URL доступен по запросу скрипта compare_pair.sh.

## Трудные места

- id: NM-01 | ожидание: перевод | описание: **distribution / распределение** — основной термин темы. 11-en L12: «its distribution, or how the data is organized along an axis»; L14: «the distributions of data in this dataset». Не путать со статистическим термином «распределение» (distribution) в математической статистике 06–08 — здесь это визуальное представление частот значений, а не формула $N(\mu, \sigma^2)$.
- id: NM-02 | ожидание: не-перевод | описание: **histogram / гистограмма** — 11-en L46: «Working with histograms», L54: «distribution over the entire dataset». Функция matplotlib `plt.hist()` или `.plot(kind='hist')`. Параметр `bins` (L56: `bins = 10`, L59: `bins = 30`, L66: `bins = 40`) — число интервалов, не переводится в коде.
- id: NM-03 | ожидание: не-перевод | описание: **scatter plot / диаграмма рассеяния** — 11-en L32: «using a scatter plot». Код L35: `birds.plot(kind='scatter', x='MaxLength', y='Order', ...)`.
- id: NM-04 | ожидание: перевод | описание: **correlation / корреляция** — 11-en L88: «an expected correlation between these two elements»; L131: «not a good correlation between minimum wingspan and conservation status». В контексте графиков — визуальная связь, не формальный коэффициент корреляции Пирсона.
- id: NM-05 | ожидание: перевод | описание: **outlier / выброс** — 11-en L7: «visualizing outliers»; L149: «outliers as always will make your charts behave badly». Контекст визуализации: точки, выбивающиеся из общего распределения на гистограмме/графике.
- id: NM-06 | ожидание: не-перевод | описание: **density plot / плотностной график** — 11-en L135: «a smoother density chart... try a density plot». Seaborn функция `sns.kdeplot()`. Термин KDE = Kernel Density Estimation — оценка плотности ядром. В ru L133: «Плотностные графики». Параметр `bw_adjust` (L159: `bw_adjust=.2`) — bandwidth adjust, параметр сглаживания, не переводится.
- id: NM-07 | ожидание: не-перевод | описание: **KDE / kernel density estimation** — 11-en L149: «KDE can produce a plot that is less cluttered». Аббревиатура, не переводится.
- id: NM-08 | ожидание: не-перевод | описание: **IUCN Red List Categories / Категории МСОП** — 11-en L97-104: CR (Critically Endangered), EN (Endangered), EX (Extinct), LC (Least Concern), NT (Near Threatened), VU (Vulnerable). Эти сокращения сохраняются в коде (L109-L114: `ConservationStatus=='CR'` и т.д.) как значения столбца CSV.
- id: NM-09 | ожидание: не-перевод | описание: **filteredBirds dataframe** — имя переменной pandas DataFrame, 11-en L106: «Using the filteredBirds dataframe».
- id: NM-10 | ожидание: не-перевод | описание: **conservation status / статус сохранности** — столбец CSV `ConservationStatus`. Названия категорий IUCN: CR/EN/EX/LC/NT/VU не переводятся ни в коде, ни в тексте (L99-104).
- id: NM-11 | ожидание: не-перевод | описание: **MaxBodyMass / MaxLength / MinWingspan** — имена столбцов CSV, код 11-en L51: `birds['MaxBodyMass']`, L69: `filteredBirds[(birds['MaxBodyMass'] > 1) & (birds['MaxBodyMass'] < 60)]`. Не переводятся.
- id: NM-12 | ожидание: не-перевод | описание: **hue parameter** — 11-en L173: `hue="Order"`, L184: `hue="ConservationStatus"`. Параметр seaborn для раскраски по категориальной переменной.
- id: NM-13 | ожидание: не-перевод | описание: **palette parameter** — 11-en L174: `palette="crest"`. Строковый параметр стиля цветов, не переводится.
- id: NM-14 | ожидание: не-перевод | описание: **common_norm, fill, alpha, linewidth** — параметры `sns.kdeplot()`, L174-176. Числовые и булевы параметры, не переводятся.
- id: NM-15 | ожидание: перевод | описание: **datset / датасет** — 11-en L106 встречается "dataframe". В ru L106 «dataframe filteredBirds». Транслитерации не используются — сохраняется латиница.
- id: NM-16 | ожидание: не-перевод | описание: **CSV path**: `../../data/birds.csv` — путь к файлу (L19).
- id: NM-17 | ожидание: перевод | описание: **notebook.ipynb** — файл блокнота урока (L14).
- id: NM-18 | ожидание: перевод | описание: **эмодзи**: ✅ (checked markers, L75, L167), 🚀 (challenge header, L191).

## Что должен сохранить перевод

```invariants
https://seaborn.pydata.org/generated/seaborn.kdeplot.html
https://ff-quizzes.netlify.app/en/ds/quiz/18
https://ff-quizzes.netlify.app/en/ds/quiz/19
images/histogram-conservation-wb.png
filteredBirds.ConservationStatus
https://www.iucnredlist.org/
https://sketchthedocs.dev
https://twitter.com/nitya
images/scatter-wb.png
import seaborn as sns
../../data/birds.csv
images/density1.png
images/density2.png
images/density3.png
images/density4.png
images/dist1-wb.png
images/dist2-wb.png
images/dist3-wb.png
images/2D-wb.png
images/multi.png
['MaxBodyMass']
ax.hist2d(x, y)
notebook.ipynb
birds.head()
plt.legend()
MinWingspan
common_norm
plt.show()
MaxLength
MinLength
bw_adjust
linewidth
**kwargs
palette
Order
alpha
color
label
'CR'
'EN'
'EX'
'LC'
'NT'
'VU'
bins
fill
```
