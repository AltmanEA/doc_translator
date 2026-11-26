# Manifest — домен «Программирование»

Пары документов `docs/NN-slug/` со сверкой en ↔ ru.

| NN | тема | язык | эталон | объём слов | источник | лицензия | трудные места |
|---|---|---|---|---|---|---|---|
| 01 | работа со строками в JavaScript | en | MDN Learn / Strings | ~571 (long) | https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Scripting/Strings | CC-BY-SA 2.5 | template literal, escape sequences, concatention |
| 01 | работа со строками в JavaScript | ru | MDN Learn / Строки | ~1125 (long) | https://developer.mozilla.org/ru/docs/Learn_web_development/Core/Scripting/Strings | CC-BY-SA 2.5 | template literal, escape sequences, unmatched quote |
| 02 | обещания и async/await | en | MDN Learn / Promises | ~467 (long) | https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Async_JS/Promises | CC-BY-SA 2.5 | pending/resolved/rejected, resolve vs reject, chaining |
| 02 | обещания и async/await | ru | MDN Learn / async и await | ~384 (long) | https://developer.mozilla.org/ru/docs/Learn_web_development/Extensions/Async_JS/Promises | CC-BY-SA 2.5 | структура разделов расходятся, scope как латиница |
| 03 | массивы в JavaScript | en | MDN Learn / Arrays | ~1801 (long) | https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Scripting/Arrays | CC-BY-SA 2.5 | indexOf, push/pop/unshift/shift, splice vs slice |
| 03 | массивы в JavaScript | ru | MDN Learn / Массивы | ~1726 (long) | https://developer.mozilla.org/ru/docs/Learn_web_development/Core/Scripting/Arrays | CC-BY-SA 2.5 | spread/rest, typeof, iteration |
| 04 | функции как блоки кода | en | MDN Learn / Functions | ~1162 (long) | https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Scripting/Functions | CC-BY-SA 2.5 | scope, arrow function, default parameter |
| 04 | функции как блоки кода | ru | MDN Learn / Функции | ~1937 (long) | https://developer.mozilla.org/ru/docs/Learn_web_development/Core/Scripting/Functions | CC-BY-SA 2.5 | scope латиницей, anonymous vs arrow, this keyword |
| 05 | Object.entries() | en | MDN Reference / Object.entries | ~296 | https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Object/entries | CC-BY-SA 2.5 | enumerable, prototype chain, property key |
| 05 | Object.entries() | ru | MDN Reference / Object.entries | ~227 | https://developer.mozilla.org/ru/docs/Web/JavaScript/Reference/Global_Objects/Object/entries | CC-BY-SA 2.5 | перечислимые свойства, цепочка прототипов, coerce |
| 06 | String.prototype.match() | en | MDN Reference / String/match | ~613 | https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/String/match | CC-BY-SA 2.5 | capturing group, global flag, Symbol.match |
| 06 | String.prototype.match() | ru | MDN Reference / String/match | ~285 | https://developer.mozilla.org/ru/docs/Web/JavaScript/Reference/Global_Objects/String/match | CC-BY-SA 2.5 | захватывающая группа, флаг глобальности, приведён к RegExp |
| 07 | Intl.Collator | en | MDN Reference / Intl/Collator | ~306 | https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl/Collator | CC-BY-SA 2.5 | locale, collation, caseFirst, sensitivity |
| 07 | Intl.Collator | ru | MDN Reference / Intl/Collator | ~272 | https://developer.mozilla.org/ru/docs/Web/JavaScript/Reference/Global_Objects/Intl/Collator | CC-BY-SA 2.5 | локаль, коллактор, @@toStringTag |

### Пояснения

**Объем** — количество слов прозы (без содержимого блоков ```js ... ```). Подсчитано автоматически после вычленения строк вне кодовых блоков.

**long** — пометка для пар из длинных глав MDN Learn (1000+ слов), существующих до этого задания. Пары 05–07 — короткие справочные страницы (300–900 слов).

**Эталон** — краткое описание источника оригинального текста.

**Источник** — полный URL страницы на MDN.

**Лицензия** — подтверждена через <https://github.com/mdn/content/blob/main/LICENSE.md> (CC-BY-SA 2.5).

### Статус no-reference / неподтверждённые

Все пары используют материалы из `mdn/content` (en → `/files/en-us/web/javascript/...`) и `mdn/translated-content` (ru → `/files/ru/web/javascript/...`). Лицензия CC-BY-SA 2.5 подтверждена обоим репозиториям. Нет статусов `no-reference` — все файлы существуют на обоих языках.
