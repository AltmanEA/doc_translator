# Manifest — домен «Математика и статистика»

Объёмы — слова прозы вне fenced-блоков (счётчик `testbed/tools/prose_words.py`, пересчёт 2026-11-25).
Пары 09–13 — побайтовые копии `microsoft/Data-Science-For-Beginners` (MIT), ru — официальный
перевод сообщества (`translations/ru/`), верификация `raw-побайтово` (check_pair OK по всем
10 файлам). Пары 06–08 — en-only `no-reference`: en-статьи Википедии (CC BY-SA 4.0);
ru-статьи по тем же темам — самостоятельные, не переводы (доказательства в NOTES каждой пары);
ru-копии удалены (рабочий архив `.scratch` вне репозитория очищен после приёмки).

| NN | тема | язык | эталон | объём слов (проза) | источник | лицензия | трудные места |
|---|---|---|---|---|---|---|---|
| 06 | Доверительный интервал | en | docs/06-confidence-interval/en.md | 4054 | en.wikipedia `Confidence_interval` | CC BY-SA 4.0 | power↔мощность(критерия) vs (Ватт); power, accuracy, p-value; формулы LaTeX в прозе |
| 07 | Регрессионный анализ | en | docs/07-regression-analysis/en.md | 6874 | en.wikipedia `Linear_regression` | CC BY-SA 4.0 | regression↔регресс(возврат)/регрессия(тестирование); bias↔предвзятость; recall/полнота |
| 08 | Корреляция | en | docs/08-correlation/en.md | 4902 | en.wikipedia `Correlation` | CC BY-SA 4.0 | correlation (стат.) vs (электр. связь); каталог формул |
| 09 | Подготовка данных | en | docs/09-data-preparation/en.md | 2093 | DSFB `2-Working-With-Data/08-data-preparation` | MIT | CODE-HEAVY эталон домена (36 fenced-блоков, pandas/numpy); error(bug) vs error(стат.) |
| 09 | — | ru | docs/09-data-preparation/ru.md | 1852 | DSFB `translations/ru/...` (перевод сообщества) | MIT | идентификаторы не переводить; «датасет» транслит |
| 10 | Python для работы с данными | en | docs/10-python-pandas/en.md | 2807 | DSFB `2-Working-With-Data/07-python` | MIT | 15 fenced-блоков; `groupby`, `DataFrame`; row(табл.) vs row(строка текста) |
| 10 | — | ru | docs/10-python-pandas/ru.md | 2501 | DSFB `translations/ru/...` | MIT | «датафрейм» vs DataFrame; index(табл.) vs индекс(мат.) |
| 11 | Визуализация распределений | en | docs/11-viz-distributions/en.md | 1304 | DSFB `3-Data-Visualization/10-visualization-distributions` | MIT | гистограмма, scale↔шкала(измерит.); categorical↔«качественный» (ложный друг) |
| 11 | — | ru | docs/11-viz-distributions/ru.md | 1212 | DSFB `translations/ru/...` | MIT | «график/диаграмма/фигура» — конкурирующие переводы plot |
| 12 | Визуализация зависимостей | en | docs/12-viz-relationships/en.md | 1497 | DSFB `3-Data-Visualization/12-visualization-relationships` | MIT | relationship↔родство; scatter plot↔«диаграмма рассеяния» |
| 12 | — | ru | docs/12-viz-relationships/ru.md | 1397 | DSFB `translations/ru/...` | MIT | те же |
| 13 | Визуализация зависимостей (R) | en | docs/13-r-viz-relationships/en.md | 1459 | DSFB `3-Data-Visualization/R/12-visualization-relationships` | MIT | R/ggplot2-код; accuracy vs precision — обе «точность» |
| 13 | — | ru | docs/13-r-viz-relationships/ru.md | 1367 | DSFB `translations/ru/...` | MIT | комментарии в R-коде |

## Примечания по парам

- **06/07/08 — en-only `no-reference`**: ru-статьи Википедии по темам признаны самостоятельными
  (первая ревизия + отсутствие `{{переведённая статья}}` — в NOTES), пары не образуют.
- **09 — code-heavy эталон домена**: 36 fenced-блоков, идентификаторы pandas/numpy — не переводятся.
- **10**: рядом «строка таблицы» (row) и «строка» текста — зафиксировано в глоссарии.
- **11–12**: терминологическое ядро визуализации; конкурирующие переводы (график/диаграмма/фигура)
  — тест на единообразие словаря конвейера.
- **13**: R-версия урока 12 (ggplot2) + accuracy/precision — главная омонимная ловушка домена.
- Лицензии: MIT — LICENSE репозитория Microsoft Data-Science-For-Beginners (подтверждено raw);
  CC BY-SA 4.0 — стандартная лицензия Wikimedia (Terms), для en-статей.
