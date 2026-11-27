# NOTES — функции как блоки переиспользуемого кода

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Scripting/Functions | MDN Web Docs, Mozilla | CC-BY-SA 2.5 | 2026-11-25 |
| ru | https://developer.mozilla.org/ru/docs/Learn_web_development/Core/Scripting/Functions | MDN Web Docs (рус.), сообщество переводчиков | CC-BY-SA 2.5 | 2026-11-25 |

Лицензия подтверждена на странице проекта: <https://github.com/mdn/content/blob/main/LICENSE.md>
(CC-BY-SA 2.5 для контента).

## Совпадение пар

Пары **частично совпадают**: общие темы есть в обеих версиях, но структура разделов различается.

EN H2-разделы: Where do I find functions? → Built-in browser functions → Functions versus methods → Invoking functions → Function arguments and parameters → Anonymous functions and arrow functions → Function scope and conflicts → Summary → See also.

RU H2-разделы: Где можно встретить функции? → Встроенные функции браузера → Функции или методы → Пользовательские функции → Вызов функций → Безымянные функции → Параметры функции → Область видимости функции и конфликты → Заключение → Смотрите также.

Расхождения:
- EN объединяет «arguments and parameters» в один раздел; RU разделяет их: «Параметры функции» вынесен отдельно.
- EN содержит подразделы «Optional parameters» и «Default parameters»; RU не имеет отдельных подразделов по этим темам — информация включена в общий текст без структурирования подзаголовками h3.
- EN имеет подраздел h4 «An aside on loop and conditional scope» внутри «Playing with scope»; RU заменена на «Активное обучение: игра с scope» и добавлен подраздел «Функции внутри функций» (отсутствует в EN).
- EN содержит англоязычное слово *scope* в заголовке RU-подраздела («игра с scope») — это случай, когда переводчик оставил английский термин без перевода, сославшись на знакомство читателя.
- EN имеет 33 блока ```js ... ```, RU — 31 блок. Разница вызвана тем, что в RU некоторые примеры объединены или сокращены.

Замечания: в разделе EN «Anonymous functions and arrow functions» пример live-sample называется `Arrow function live sample`; в RU аналогичный блок отсутствует в тексте markdown (возможно, удалён при переводе из-за проблем с интеграцией). Объем текста: EN ~3369 слов, RU ~2458 слов — значительное сокращение в русском варианте.

## Трудные места

- id: NM-01 | ожидание: перевод | описание: **scope / область видимости**: термин обозначает контекст выполнения, в котором доступны переменные. Модель может перевести как «масштаб» (общее значение), что неверно. В RU часто оставляют *scope* латиницей (см. заголовок подраздела).
- id: NM-02 | ожидание: не-перевод | описание: **anonymous function / стрелочная функция**: два типа функций. Английская модель `const greet = function() { ... }` vs стрелочная `const greet = () => { ... }`. Термины нельзя перемешивать.
- id: NM-03 | ожидание: не-перевод | описание: **arrow function**: стрелочная функция ES6. Синтаксис `=>` — не переводить.
- id: NM-04 | ожидание: не-перевод | описание: **default parameter / optional parameter**: два разных механизма. Default параметр задаётся через `param = value` (assign default); optional — проверка на `undefined` вручную. Модель может объединить их в один термин «необязательный».
- id: NM-05 | ожидание: не-перевод | описание: **`this` keyword**: ключевое слово JS, меняющее значение в зависимости от контекста вызова. Не переводить.
- id: NM-06 | ожидание: не-перевод | описание: **`return` statement**: оператор возврата значения. Не переводить.
- id: NM-07 | ожидание: не-перевод | описание: **built-in function vs method**: в EN различаются «функции» (`prompt()`, `alert()`) и «методы» (`str.toLowerCase()`). В русском тексте используется то же различие: «встроенная функция» против «метод объекта».
- id: NM-08 | ожидание: перевод | описание: **conflict** (в «Function scope and conflicts»): здесь означает конфликт имён переменных, а не технические конфликты ресурсов.

## Что должен сохранить перевод

```invariants
https://mdn.github.io/learning-area/javascript/building-blocks/functions/conflict.html
js
   output(y);
   output(z);
{{htmlelement("canvas")}}
<script src="second.js">
<script src="first.js">
{{glossary("scope")}}
js
   a();
   b();
js
   output(x);
Math.random()
greeting()
</script>
replace()
<script>
output()
[!NOTE]
draw()
join()
Array
,
```
