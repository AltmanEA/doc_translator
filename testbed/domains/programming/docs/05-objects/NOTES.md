# NOTES — Object.entries()

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Object/entries | MDN Web Docs, Mozilla | CC-BY-SA 2.5 | 2026-11-25 |
| ru | https://developer.mozilla.org/ru/docs/Web/JavaScript/Reference/Global_Objects/Object/entries | MDN Web Docs (рус.), сообщество переводчиков | CC-BY-SA 2.5 | 2026-11-25 |

Лицензия подтверждена на странице проекта: <https://github.com/mdn/content/blob/main/LICENSE.md>
(CC-BY-SA 2.5 для контента).

## Совпадение пар

Пары **частично совпадают** по структуре разделов.

Английская версия имеет h2-разделы: Syntax → Description → Examples (4 подраздела) → Specifications → Browser compatibility → See also.

Русская версия имеет h2-разделы: Синтаксис → Описание → Примеры → Полифил → Спецификации → Совместимость с браузерами → Смотрите также.

Расхождения:
- EN содержит подзаголовок «Converting an Object to a Map» как отдельный подраздел в Examples; RU выносит это в самостоятельный h2 «Преобразование `Object` в `Map`».
- EN содержит подзаголовок «Using Object.entries() on primitives»; RU включает этот материал в основной блок Примеров, без отдельного заголовка.
- RU содержит дополнительный раздел h2 «Полифил», отсутствующий в EN версии (в EN полифил упомянут лишь в разделе See also).
- В EN примеры используют `const`, в RU большинство примеров используют `var`.
- Структура раздела Examples в EN более детализирована (4 подраздела h3), в RU — один общий h2 «Примеры» с двумя блоками кода подряд.
- Раздел See also: RU исключает ссылку на [Enumerability and ownership of properties](/en-US/docs/Web/JavaScript/Guide/Enumerability_and_ownership_of_properties) (заменена перенаправленной ссылкой `/ru/docs/...`); RU добавляет `{{experimental_inline}}` к `Object.values()` — маркер, которого нет в EN.

## Трудные места

1. **enumerable / перечислимый**: термин обозначает свойства, доступные для итерации через `for...in` и `Object.entries()`. Не путать с обычным английским значением. Ключевое свойство `enumerable` у дескриптора — не переводится.
2. **key-value pairs / пары ключ-значение**: термин обозначает структуру данных `[key, value]`. В контексте JS — это массив из двух элементов.
3. **prototype chain / цепочка прототипов**: механизм наследования в JS. Отличие от обычного цикла `for...in` заключается именно в том, что `for...in` включает свойства из цепочки прототипов, а `Object.entries()` — нет.
4. **propertyIsEnumerable()**: метод объекта. Идентификатор не переводить.
5. **coerced to objects / приведены к объектам**: термин преобразования типов (type coercion).
6. **`obj`**: параметр метода. Это имя переменной, а не слово для перевода.
7. **`array` / `map`**: типы данных JS. Термины, которые часто остаются латиницей или становятся «массивом» / «мапой».

## Что должен сохранить перевод

- Полностью все блоки кода ```js ... ```` — каждый символ, включая `console.log(Object.entries(obj))`, `new Map(Object.entries(obj))`.
- Все имена переменных в коде: `object`, `object1`, `obj`, `an_obj`, `my_obj`, `getFoo`, `key`, `value`, `foo`, `bar`, `baz`, `map`, `a`, `b`, `c`, `100`, `0`, `1`, `2`.
- Все строковые литералы внутри кода: `"some string"`, `"somestring"`, `"a"`, `"b"`, `"c"`, `"foo"`, `"bar"`, `"baz"`, `"f"`, `"o"`.
- Все pazuuls-маркеры `{{InteractiveExample(...)}}`, `{{JSRef}}`, `{{jsxref("Statements/for...in", "for...in")}}`, `{{jsxref("Object.keys()")}}`, `{{Specifications}}`, `{{Compat}}` — оставить без изменений.
- Все относительные URL-ссылки `/en-US/docs/...` и `/ru/docs/...`.
- Флаг `-` в маркированном списке параметров — Markdown-разметка.
- Текст комментариев: `// Expected output:`, `// getFoo is a non-enumerable property`, `// Strings have indices as enumerable own properties`.
- Интерактивный пример `interactive-example` — содержимое между ```js interactive-example оставить без изменений.
