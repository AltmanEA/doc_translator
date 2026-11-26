# NOTES — обещания и async/await

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Async_JS/Promises | MDN Web Docs, Mozilla | CC-BY-SA 2.5 | 2026-11-25 |
| ru | https://developer.mozilla.org/ru/docs/Learn_web_development/Extensions/Async_JS/Promises | MDN Web Docs (рус.), сообщество переводчиков | CC-BY-SA 2.5 | 2026-11-25 |

Лицензия подтверждена на странице проекта: <https://github.com/mdn/content/blob/main/LICENSE.md>
(CC-BY-SA 2.5 для контента).

## Совпадение пар

Пары **расходятся по структуре**. Английская версия содержит разделы:
Using the fetch() API → Chaining promises → Catching errors → Promise terminology → Combining multiple promises → async and await → Summary → See also.

Русская версия имеет совершенно другую структуру:
Основы async/await → Переписываем Promises с использованием async/await → Await и Promise.all() → Недостатки async/await → Async/await class methods → Browser support (Поддержка браузерами) → Заключение.

Существенные расхождения:
- EN начинается с практического использования `fetch()` и цепочек промисов; RU сразу переходит к `async`/`await`.
- Разделы EN «Catch errors» и «Promise terminology» отсутствуют в RU напрямую — обработка ошибок интегрирована в раздел «Переписываем Promises».
- Термин «promise resolution» описан в разделе EN «Promise terminology», но отсутствует в RU.
- В RU есть дополнительный раздел «Недостатки async/await» и «Async/await class methods» — материал, не присутствующий в текущем виде в EN-версии.
- В RU есть подраздел «Минуточку, а как это все работает?» — пояснительный блок об исполнении внутри движка JS, которого нет в EN-версии этого раздела.
- EN имеет разделы «See also» со ссылками на внешние ресурсы (PouchDB article by Nolan Lawson); RU — аналогичный список.

Переводчик полностью перекомпоновал содержание, переставив темы. Это **не частичное совпадение**: разные разделы содержат разный материал, хотя тема общая. Конвейер должен учесть это при сверке строк.

## Трудные места

1. **pending / resolved / rejected**: термины состояния промиса. В RU pending переведён как «ожидание», resolved — не переведён дословно (контекст объяснён), rejected — «отклонён» или «отклонённый». Важно сохранить контекстную точность: «resolved» ≠ «успешный» (промис может быть resolved с value, содержащим ошибку через `throw`).
2. **resolve / reject**: два разных смысла. `resolve()` — функция-аргумент `new Promise()` (перевести как «разрешить промис»). `reject()` — отклонить. Модель путает с общими английскими значениями.
3. **`await` keyword**: ключевое слово языка. Не переводить ни в коде, ни в пояснениях.
4. **`async` keyword**: ключевое слово языка. Не переводить.
5. **chaining promises**: термин обозначает последовательное соединение `.then()` вызовов. В RU обычно называется «цепочкой промисов».
6. **`response.ok`, `response.status`**: свойства объекта Response — однословные поля JS-объекта. Не переводить, даже если выглядят как слова.
7. **`try...catch` block**: конструкция обработки ошибок. Не переводить.
8. **`TypeError: Failed to fetch`**: точный текст ошибки. Не перефразировать.

## Что должен сохранить перевод

- Полностью весь код ```js ... ``` — каждый символ включая `await`, `async`, `try`, `catch`, `throw`, `.then()`, `.catch()`.
- Все строковые литералы: `"https://mdn.github.io/learning-area/javascript/apis/fetching-data/can-store/products.json"`, `` `${response.url}: ${response.status}` ``, `Failed to fetch: TypeError: Failed to fetch`, `Could not get products`.
- Имена переменных: `response`, `data`, `error`, `promise`, `fetchedData`, `fetchPromise1`, `fetchPromise2`, `fetchPromise3`, `myFunction`.
- URL-ссылки: `https://mdn.github.io/...`, `https://pouchdb.com/...`, `https://thenewtoys.dev/...`.
- Pazuuls-маркеры: `{{jsxref("Promise", "Promise")}}`, `{{jsxref("Promise.any", "Promise.any()")}}`, etc.
- Текст ошибок: `HTTP error: ${response.status}`, `promise is a Promise object, so this will not work`.
- Символы в коде: `$`, `{ }`, `=>`, `!`, `===` — не заменять эквивалентами на русском.
