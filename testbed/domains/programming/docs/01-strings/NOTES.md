# NOTES — работа со строками в JavaScript

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Scripting/Strings | MDN Web Docs, Mozilla | CC-BY-SA 2.5 | 2026-11-25 |
| ru | https://developer.mozilla.org/ru/docs/Learn_web_development/Core/Scripting/Strings | MDN Web Docs (рус.), сообщество переводчиков | CC-BY-SA 2.5 | 2026-11-25 |

Лицензия подтверждена на странице проекта: <https://github.com/mdn/content/blob/main/LICENSE.md>
(CC-BY-SA 2.5 для контента).

## Совпадение пар

Пары **полностью совпадают** по разделам: The power of words → Сила слов, Declaring strings → Строки — основы, Single quotes / double quotes / backticks → Одиночные кавычки / двойные кавычки / бэк-тиксы, Embedding JavaScript → Встраивание JavaScript, Concatenation → Конкатенация строк, Multiline strings → Многострочный текст, Including quotes → Включение кавычек, Numbers vs. strings → Числа и строки, Summary → Заключение.

Русская версия перевела весь связный текст корректно. Пример расхождений: заголовок «Single quotes, double quotes, and backticks» переведён как «Одиночные кавычки, двойные кавычки и бэк-тикс» (множественное число сохранено только для первого члена перечисления, что не влияет на смысл).

Замечания: в обеих версиях сохранены внутренние перекрёстные ссылки `{{glossary(...)}}`, `{{jsxref(...)}}` — эти маркеры не переводятся. HTML-таблицы `<table>` с мета-данными (Prerequisites / Learning outcomes) также сохранены без изменений в обеих версиях, хотя таблица en имеет больше столбцов в заголовках (`th scope="row"`), а ru использует тот же шаблон.

## Трудные места

1. **Конкатенация**: термин обозначает объединение строк оператором `+`. В других контекстах может означать конкатенацию данных, видео и т.д., но здесь специфично для JS-строк.
2. **template literal**: в русской версии назван «литерал шаблона» — калька; во многих русскоязычных источниках «строковый литерал» или просто template string. Модель может случайно перевести как «буквальный шаблон».
3. **escape sequences**: технические последовательности `\"`, `\\`, `\n` — не переводить; это названия управляющих символов в JS.
4. **Unmatched quote / unterminated string literal**: тексты ошибок консоли — это точные сообщения браузера. Их нельзя перефразировать или допереводить.
5. **Template literals vs. string literals**: различие между обычными строковыми литералами в одинарных/двойных кавычках и template literal в обратных кавычках — модель может смешать эти понятия.

## Что должен сохранить перевод

- Полностью все блоки кода ```js ... ``` и ```js example-bad ... ``` — ни один символ кода не менять.
- Все имена переменных в коде: `string`, `badString`, `coolBandName`, `number`, `myString`, `myNum`, `song`, `score`, `highestScore`, `output`, `newline`, `bigmouth`, `single`, `double`, `backtick`, `name`, `greeting`, `greeting2`, `greeting3`, `name2`, `name3`, `joined`, `response`, `button`.
- Все строковые литералы внутри кода: `"The revolution will not be televised."`, `"Hello"`, `"What is your name?"`, etc.
- Все pazuuls-маркеры `{{glossary("HTML")}}`, `{{glossary("CSS")}}`, `{{domxref(...)}}`, `{{jsxref(...)}}`, `{{EmbedLiveSample(...)}}` — оставить без изменений.
- Все относительные URL-ссылки `/en-US/docs/...` и `/ru/docs/...`.
- Текст комментариев в блоках кода: `// "Hello, Chris"`, `/* ... */` многострочные комментарии.
