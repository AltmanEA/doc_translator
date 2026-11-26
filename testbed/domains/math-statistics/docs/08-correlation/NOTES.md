# NOTES — Корреляция / Correlation

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://en.wikipedia.org/w/index.php?title=Correlation&action=raw&printable=yes> | Wikipedia contributors | CC BY-SA 4.0 | 2026-11-25 |

## Причина no-reference

Статус: `status: no-reference (en)`. Русский файл `ru.md` отсутствует — удалён владельцем (ru-статьи Википедии признаны самостоятельными, не переводами).

### Доказательства отсутствия шаблона `{{переведённая статья}}`:

Англоязычная статья «Correlation» (`https://en.wikipedia.org/wiki/Correlation`) создана анонимным пользователем **18.87.0.115** при первой ревизии, timestamp `2002-12-11T23:43:17Z`, комментарий пустой. Это оригинальная статья — первичный источник.

Русскоязычная статья «Корреляция» создана анонимно, пользователь **217.23.67.208**, timestamp `2005-02-05T00:07:24Z`, комментарий пустой. Статья создана независимо. Шаблон `{{переведённая статья}}` отсутствует в обеих версиях (проверено raw-выгрузкой ru-wiki: `https://ru.wikipedia.org/w/index.php?title=%D0%9A%D0%BE%D1%80%D1%80%D0%B5%D0%BB%D1%8F%D1%86%D0%B8%D1%8F&action=raw`).

Различия структуры источников:
- EN: Coefficients → Common misconceptions → Properties → Correlation matrices → Bivariate normal distribution → Other measures of association → See also → References → Further reading → External links.
- RU: Корреляция и взаимосвязь величин → Показатели корреляции → Свойства коэффициента корреляции → Корреляционный анализ → См. также → Примечания → Литература → Ссылки.

Обе версии являются самостоятельными статьями одного термина, а не переводом друг друга.

### Где ru-файлы сейчас

Файл `ru.md` пары 08 удалён владельцем; рабочий архив `.scratch` (вне репозитория) очищен после приёмки. Утрата незначима: удалённая копия не была переводом (см. «Причина no-reference»), при необходимости ru-текст по теме берётся из `ru.wikipedia.org` по raw-URL.

### Проверка added=0 через check_pair против en-wiki

Файл `en.md` пары 08 — точная копия `action=raw&printable=yes` английской Википедии: `added=0`, `removed=0`, `verdict: OK` (подтверждено скриптом check_pair.sh).

### Лицензия

Статья опубликована под лицензией CC BY-SA 4.0 (Terms of Use Wikimedia Foundation, <https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use>). URL-формат для raw-загрузки: `https://en.wikipedia.org/w/index.php?title=<Стр>&action=raw` / `https://ru.wikipedia.org/w/index.php?title=<Стр>&action=raw`.

## Трудные места

- **Correlation** vs **Association** — «корреляция» (обычно линейная связь) vs «ассоциация» (общее отношение между переменными). Английский текст чётко различает эти понятия; русский чаще использует «корреляция» обобщённо.
- **Product-moment coefficient** — «моментный коэффициент», точнее «коэффициент корреляции Пирсона».
- **Rank correlation** — «ранговая корреляция» или «корреляция рангов».
- **Independence of stochastic processes** — «независимость стохастических процессов».
- **Uncorrelatedness ≠ Independence** — «отсутствие корреляции ≠ независимость». Ключевой нюанс: нулевая корреляция означает отсутствие *линейной* связи, но не исключает нелинейную зависимость.
- **Bivariate normal distribution** — «совместное нормальное распределение»; русская статья этот раздел пропускает.
- **Scatter plot** — «диаграмма рассеяния» или «размаха точек».
- **Sensitivity to the data distribution** — «чувствительность к распределению данных».

## Что должен сохранить перевод

1. Формула Пирсона: $r = \frac{\sum(x_i - \bar{x})(y_i - \bar{y})}{\sqrt{\sum(x_i - \bar{x})^2 \sum(y_i - \bar{y})^2}}$
2. Формула ковариации: $\text{Cov}(X,Y) = E[(X-\mu_X)(Y-\mu_Y)]$
3. Коэффициент Спирмена: $\rho = 1 - \frac{6\sum d_i^2}{n(n^2-1)}$
4. Перекрёстные ссылки на Pearson coefficient, Spearman rank, Kendall tau.
5. Таблицы/формулы дисперсии выборочной.
6. При переписывании новой пары копировать файлы напрямую из RAW-URL без любого изменения.
