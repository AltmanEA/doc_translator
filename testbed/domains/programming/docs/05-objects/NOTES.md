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

- id: NM-01 | ожидание: не-перевод | описание: **enumerable / перечислимый**: термин обозначает свойства, доступные для итерации через `for...in` и `Object.entries()`. Не путать с обычным английским значением. Ключевое свойство `enumerable` у дескриптора — не переводится.
- id: NM-02 | ожидание: не-перевод | описание: **key-value pairs / пары ключ-значение**: термин обозначает структуру данных `[key, value]`. В контексте JS — это массив из двух элементов.
- id: NM-03 | ожидание: не-перевод | описание: **prototype chain / цепочка прототипов**: механизм наследования в JS. Отличие от обычного цикла `for...in` заключается именно в том, что `for...in` включает свойства из цепочки прототипов, а `Object.entries()` — нет.
- id: NM-04 | ожидание: не-перевод | описание: **propertyIsEnumerable()**: метод объекта. Идентификатор не переводить.
- id: NM-05 | ожидание: перевод | описание: **coerced to objects / приведены к объектам**: термин преобразования типов (type coercion).
- id: NM-06 | ожидание: не-перевод | описание: **`obj`**: параметр метода. Это имя переменной, а не слово для перевода.
- id: NM-07 | ожидание: не-перевод | описание: **`array` / `map`**: типы данных JS. Термины, которые часто остаются латиницей или становятся «массивом» / «мапой».

## Что должен сохранить перевод

```invariants
{{InteractiveExample("JavaScript Demo: Object.entries()")}}
{{jsxref("Object.prototype.propertyIsEnumerable()")}}
{{jsxref("Statements/for...in", "for...in")}}
{{jsxref("Object.getOwnPropertyNames()")}}
{{jsxref("Object.create()")}}
{{jsxref("Object.values()")}}
{{jsxref("Object.keys()")}}
{{jsxref("Object")}}
{{Specifications}}
{{jsxref("Map")}}
[key, value]
{{Compat}}
```
