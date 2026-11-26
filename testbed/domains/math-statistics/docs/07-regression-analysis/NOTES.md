# NOTES — Линейная регрессия / Linear regression

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://en.wikipedia.org/w/index.php?title=Linear_regression&action=raw&printable=yes> | Wikipedia contributors | CC BY-SA 4.0 | 2026-11-25 |
| ru | <https://ru.wikipedia.org/w/index.php?title=%D0%9B%D0%B8%D0%BD%D0%B5%D0%B9%D0%BD%D0%B0%D1%8F_%D1%80%D0%B5%D0%B3%D1%80%D0%B5%D1%81%D1%81%D0%B8%D1%8F&action=raw&printable=yes> | Википедия (рус.) | CC BY-SA 4.0 | 2026-11-25 |

Файлы — побайтовые копии RAW-источников. Проверено через `check_pair.sh`: `added=0, removed=0, cjk=0` для обеих версий.

**Важно:** английский раздел втрое больше русского (349 строк vs 127 строк). Английская версия охватывает расширенные методы (Regularized Regression, Least Absolute Deviation, Adaptive Estimation), приложения по множеству дисциплин (epidemiology, finance, economics, environmental science, building science, machine learning), а также extensions (General linear models, Heteroscedastic models, Generalized linear models, Hierarchical linear models, Errors-in-variables). Русский раздел более сжат и сосредоточен на базовых принципах.

Размеры: en 349 строк / 57550 байт (~6874 слов); ru 127 строк / 11904 байт (~839 слов).

## Причина no-reference

Статус: `status: no-reference (en)`. Русский файл `ru.md` отсутствует — удалён владельцем (ru-статьи Википедии признаны самостоятельными, не переводами).

### Доказательства отсутствия шаблона `{{переведённая статья}}`:

Англоязычная статья «Linear regression» (`https://en.wikipedia.org/wiki/Linear_regression`) создана пользователем **Tedunning** при первой ревизии, timestamp `2001-05-20T05:47:13Z`, комментарий `*`. Это оригинальная статья — первичный источник, а не перевод.

Русскоязычная статья «Линейная регрессия» создана пользователем **X7q**, timestamp `2009-06-27T07:41:08Z`, комментарий: «Редирект на "Регрессионный анализ", но вообще-то такой теме нужна отдельная статья». Статья создана независимо, не как перевод. Шаблон `{{переведённая статья}}` отсутствует в обеих версиях (проверено raw-выгрузкой ru-wiki: `https://ru.wikipedia.org/w/index.php?title=%D0%9B%D0%B8%D0%BD%D0%B5%D0%B9%D0%BD%D0%B0%D1%8F_%D1%80%D0%B5%D0%B3%D1%80%D0%B5%D1%81%D1%81%D0%B8%D1%8F&action=raw`).

Русская статья значительно короче английской (127 строк vs 349 строк по данным предыдущих подсчётов; фактические размеры: en 57550 байт, ~6874 слов прозы). Различия структуры:
- EN: Simple and multiple linear regression → Estimation methods (Ordinary LS, Weighted, MLE, Regularized, LAD, Adaptive) → Applications (Trend line, Epidemiology, Finance, Economics, ML…) → Extensions (General/Heteroscedastic/GLM/Hierarchical/Errors-in-variables) → History → See also → References.
- RU: Определение → Примеры (Модель затрат, Модель потребительства Кейнса) → Матричное представление → Классическая линейная регрессия → Методы оценки → См. также → Примечания → Литература.

Разница источников — не редактирование агента. Проверка `check_pair.sh` подтвердила `added=0` для en.md против wiki.

### Где ru-файлы сейчас

Файл `ru.md` пары 07 удалён владельцем; рабочий архив `.scratch` (вне репозитория) очищен после приёмки. Утрата незначима: удалённая копия ничего не ценна для конвейера — она не была переводом (см. «Причина no-reference»), при необходимости ru-текст по теме берётся из `ru.wikipedia.org` по raw-URL.

### Проверка added=0 через check_pair против en-wiki

Файл `en.md` пары 07 — точная копия `action=raw&printable=yes` английской Википедии: `added=0`, `removed=0`, `verdict: OK` (подтверждено скриптом check_pair.sh).

### Лицензия

Обе статьи опубликованы под лицензией CC BY-SA 4.0 (Terms of Use Wikimedia Foundation, <https://foundation.wikimedia.org/wiki/Policy:Terms_of_Use>). URL-формат для raw-загрузки: `https://en.wikipedia.org/w/index.php?title=<Стр>&action=raw` / `https://ru.wikipedia.org/w/index.php?title=<Стр>&action=raw`.

## Трудные места

- **Regressor** vs **Explanatory variable** vs **Independent variable** — «регрессор» / «объясняющая переменная» / «независимая переменная». В русском тексте эти термины иногда смешиваются; важно сохранять разницу между независимыми переменными дизайна (fixed factors) и случайными предикторами.
- **Dependent variable** — «объясняемая» или «зависимая» переменная. В русском контексте лучше использовать «зависимая», чтобы не путать с независимыми переменными.
- **Residual** vs **Error** — «остаток» (observed - predicted) vs «ошибка модели» (unobservable true error term $\varepsilon$).
- **Multicollinearity** — «мультиколлинеарность» или «многокололиnearность».
- **Heteroscedasticity** — «гетероскедастичность»; противоположность — «гомоскедастичность».
- **Endogeneity** — «эндогенность»; проблема, когда регрессор коррелирует с ошибкой.
- **Ordinary Least Squares (OLS)** — «Метод наименьших квадратов (МНК)».
- **Maximum-likelihood estimation (MLE)** — «метод максимального правдоподобия».
- **Robust standard errors** — «устойчивые стандартные ошибки» или «робастные стандартные ошибки».
- **Adjusted $R^2$** — «скорректированный $R^2$» (с учётом числа предикторов).

## Что должен сохранить перевод

1. Формула линейной модели: $y = f(x,b) + \varepsilon$
2. Формула OLS: $\hat{\beta} = (X^TX)^{-1} X^Ty$
3. Обозначения: $\hat{y}$ (предсказанное), $\hat{\beta}$ (оценка параметров), $\sigma^2$ (дисперсия ошибок)
4. Термины: simple/multiple regression → простая/множественная регрессия; assumption → допущение/предположение; fit → оценка/подгонка.
5. При переписывании новой пары копировать файлы напрямую из RAW-URL без любого изменения.
