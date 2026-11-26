# NOTES — массивы в JavaScript

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Scripting/Arrays | MDN Web Docs, Mozilla | CC-BY-SA 2.5 | 2026-11-25 |
| ru | https://developer.mozilla.org/ru/docs/Learn_web_development/Core/Scripting/Arrays | MDN Web Docs (рус.), сообщество переводчиков | CC-BY-SA 2.5 | 2026-11-25 |

Лицензия подтверждена на странице проекта: <https://github.com/mdn/content/blob/main/LICENSE.md>
(CC-BY-SA 2.5 для контента).

## Совпадение пар

Пары **сокращённо совпадают** по темам, но различаются по структуре разделов.

Английская версия (14 h2-разделов): What is an array? → Creating arrays → Finding the length → Accessing and modifying array items → Finding the index of items in an array → Adding items → Removing items → Accessing every item → Converting between strings and arrays → Printing those products → Live output → Storing the previous 5 searches → Summary → See also.

Русская версия (12 h2-разделов): Что такое массив? → Некоторые полезные методы массивов → Практика: Печать продуктов! → Практика: Топ 5 поисковых запросов → Заключение → Посмотрите также → В этом разделе.

Расхождения:
- EN имеет отдельный раздел «Finding the index of items in an array» с методом `.indexOf()`; RU включает индексацию в раздел «Получение и изменение элементов массива».
- EN разделяет «Adding items» и «Removing items» как два раздела; RU объединяет их в один подраздел «Добавление и удаление элементов массива» внутри «Некоторые полезные методы массивов».
- EN содержит интерактивные образцы (`Live output`, `Storing the previous 5 searches`); RU заменяет их на «Практика: Печать продуктов!» и «Практика: Топ 5 поисковых запросов» (статические примеры кода без `live-sample`).
- RU добавляет финальный раздел «В этом разделе», отсутствующий в EN.
- EN содержит раздел «Accessing every item» с циклом `for...of`; в RU это интегрировано в общий раздел методов.

Замечания: объём русского текста (~3025 слов) близок к английскому (~3205 слов), несмотря на меньшее число заголовков h2. Разница компенсирована более детализированными описаниями методов в RU.

## Трудные места

1. **index / indexOf**: термин обозначает позицию элемента в массиве (от 0). Метод `.indexOf()` ищет значение и возвращает индекс. Не путать с «индексом» в смысле оглавления или индекса книги.
2. **push() / pop()**: методы массива — не переводить. В русском тексте они называются «добавить в конец» / «удалить из конца» в описательном контексте, но сами имена методов остаются латиницей.
3. **spread operator (...) / rest parameter (...)**: оператор распространения и/rest-параметр. Один синтаксис `...` означает две разные вещи в разных контекстах (распаковка vs. сбор остатков параметров).
4. **unshift / shift**: методы, аналогичные push/pop, но для начала массива. Модель может спутать местами из-за схожести названий.
5. **splice()**: метод изменения массива на месте — удаляет и/или вставляет элементы. Термин-«ложный друг»: не связывать со словом «сплайс» (кулинария).
6. **slice()**: возвращает копию части массива. От splice отличить трудно по звучанию.
7. **iteration / iterate**: проитерировать, обойти цикл. В контексте JS часто используется оригинальное слово.
8. **`typeof` оператор**: результат — строковое значение `"number"`, `"string"`, `"object"` и т.д. — эти строковые значения нужно точно сохранить в коде.

## Что должен сохранить перевод

- Полностью весь код ```js ... ``` — каждый символ включая все вызовы методов (`push`, `pop`, `unshift`, `shift`, `indexOf`, `splice`, `slice`, `concat`, `join`, `split`).
- Все строковые литералы в коде: `'apples'`, `'bananas'`, `'cherries'`, `'milk'`, `'bread'`, `''`, `'blueberries'`.
- Имена переменных: `shopping`, `myArray`, `mixedList`, `first`, `second`, `third`, `lastIndex`, `products`, `newProducts`, `searches`, `outputDiv`, `prev5Searches`.
- Строковые результаты `typeof`: `"object"`, `"undefined"`, `"number"`, `"string"`.
- Все pazuuls-маркеры `{{jsxref("Array")}}`, `{{domxref(...)}}`, `{{EmbedLiveSample(...)}}`.
- Ссылки: `/en-US/docs/Learn_web_development/Core/Styling_basics`, etc.
