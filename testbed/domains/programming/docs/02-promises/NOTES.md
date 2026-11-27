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

- id: NM-01 | ожидание: перевод | описание: **pending / resolved / rejected**: термины состояния промиса. В RU pending переведён как «ожидание», resolved — не переведён дословно (контекст объяснён), rejected — «отклонён» или «отклонённый». Важно сохранить контекстную точность: «resolved» ≠ «успешный» (промис может быть resolved с value, содержащим ошибку через `throw`).
- id: NM-02 | ожидание: не-перевод | описание: **resolve / reject**: два разных смысла. `resolve()` — функция-аргумент `new Promise()` (перевести как «разрешить промис»). `reject()` — отклонить. Модель путает с общими английскими значениями.
- id: NM-03 | ожидание: не-перевод | описание: **`await` keyword**: ключевое слово языка. Не переводить ни в коде, ни в пояснениях.
- id: NM-04 | ожидание: не-перевод | описание: **`async` keyword**: ключевое слово языка. Не переводить.
- id: NM-05 | ожидание: не-перевод | описание: **chaining promises**: термин обозначает последовательное соединение `.then()` вызовов. В RU обычно называется «цепочкой промисов».
- id: NM-06 | ожидание: не-перевод | описание: **`response.ok`, `response.status`**: свойства объекта Response — однословные поля JS-объекта. Не переводить, даже если выглядят как слова.
- id: NM-07 | ожидание: не-перевод | описание: **`try...catch` block**: конструкция обработки ошибок. Не переводить.
- id: NM-08 | ожидание: не-перевод | описание: **`TypeError: Failed to fetch`**: точный текст ошибки. Не перефразировать.

## Что должен сохранить перевод

```invariants
{{PreviousMenuNext("Learn_web_development/Extensions/Async_JS/Introducing", "Learn_web_development/Extensions/Async_JS/Implementing_a_promise-based_API", "Learn_web_development/Extensions/Async_JS")}}
Promise.all()
try...catch
Promise()
.catch()
.then()
[!NOTE]
fetch()
```
