# NOTES — Intl.Collator

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Intl/Collator | MDN Web Docs, Mozilla | CC-BY-SA 2.5 | 2026-11-25 |
| ru | https://developer.mozilla.org/ru/docs/Web/JavaScript/Reference/Global_Objects/Intl/Collator | MDN Web Docs (рус.), сообщество переводчиков | CC-BY-SA 2.5 | 2026-11-25 |

Лицензия подтверждена на странице проекта: <https://github.com/mdn/content/blob/main/LICENSE.md>
(CC-BY-SA 2.5 для контента).

## Совпадение пар

Пары **полностью совпадают** по структуре разделов.

Обе версии имеют h2-разделы: Constructor → Static methods → Instance properties → Instance methods → Examples (3 подраздела) → Specifications → Browser compatibility → See also.

Расхождения минимальны и касаются только содержимого примеров и комментариев:
- EN в примере сортировки: `// Expected output: Array ["a", "ä", "z", "Z"]`; RU идентично.
- EN использует английский контекст («in German, ä sorts with a»); RU адаптирует («В немецком языке буква ä идёт рядом с буквой a»).
- EN: «In Swedish, ä sorts after z»; RU: «В шведском языке буква ä следует после буквы z».
- EN: «The results shown in the code above can vary between browsers and browser versions...»; RU: «результат, показанный в коде выше, может отличаться в зависимости от браузера и его версии, потому что возвращаемые значения зависят от реализации».
- RU включает мета-поле `l10n: sourceCommit: fb85334ffa4a2c88d209b1074909bee0e0abd57a` в frontmatter, отсутствующее в EN.
- RU добавляет ссылку на `{{jsxref("String.prototype.localeCompare()")}}` в раздел «Смотрите также», которой нет в EN (EN ссылается на неё в разделе See also, но через markdown-ссылку, а не пазул).
- В разделе Instance properties EN: `[Symbol.toStringTag]`; RU заменяет на `@@toStringTag` — это устоявшаяся запись внутреннего свойства Symbol в русской документации MDN.

## Трудные места

- id: NM-01 | ожидание: не-перевод | описание: **locale / локаль**: термин обозначает языковой стандарт (язык + регион). Не путать с locale как «местоположение» или «локальное окружение». В JS — строка вроде `"de"`, `"sv"`, `"en-US"`.
- id: NM-02 | ожидание: перевод | описание: **collation / сортировка, правило сортировки**: термин порядка сравнения строк с учётом языка. От лат. *collatio* — сопоставление.
- id: NM-03 | ожидание: не-перевод | описание: **collator / коллактор**: объект `Intl.Collator`. Термин не переводится дословно, часто остаётся как «коллактор».
- id: NM-04 | ожидание: не-перевод | описание: **caseFirst / case sensitive**: параметры конфигурации Intl API. `caseFirst: "upper"` означает, что заглавные обрабатываются до строчных. Флаг параметра — идентификатор, не переводить.
- id: NM-05 | ожидание: не-перевод | описание: **sensitivity**: параметр Intl, определяющий уровень чувствительности сравнения (`"base"`, `"accent"`, `"case"`, `"variant"`). Технический термин, не «чувствительность» в бытовом смысле.
- id: NM-06 | ожидание: не-перевод | описание: **compare function / функция сравнения**: колбек, используемый для сортировки. Возвращает -1, 0, или 1. Метод `.compare()` — не переводить.
- id: NM-07 | ожидание: перевод | описание: **instance property / свойство экземпляра**: свойство каждого конкретного объекта Collator, определённое на прототипе класса.
- id: NM-08 | ожидание: не-перевод | описание: **Static methods / Статические методы**: метод, вызываемый на самом классе `Intl.Collator`, а не на экземпляре.
- id: NM-09 | ожидание: перевод | описание: **fallback locales / резервные локали**: механизм подмены локали, если требуемая не поддерживается.

## Что должен сохранить перевод

```invariants
{{jsxref("Intl/Collator/resolvedOptions", "Intl.Collator.prototype.resolvedOptions()")}}
{{jsxref("Intl/Collator/supportedLocalesOf", "Intl.Collator.supportedLocalesOf()")}}
{{jsxref("Intl/Collator/compare", "Intl.Collator.prototype.compare()")}}
{{jsxref("Object/constructor", "Intl.Collator.prototype.constructor")}}
{{InteractiveExample("JavaScript Demo: Intl.Collator")}}
{{jsxref("Intl/Collator/Collator", "Intl.Collator()")}}
{{jsxref("Intl/Collator/Collator", "Intl.Collator")}}
{{jsxref("Object.prototype.toString()")}}
{{Specifications}}
{{jsxref("Intl")}}
{{Compat}}
```
