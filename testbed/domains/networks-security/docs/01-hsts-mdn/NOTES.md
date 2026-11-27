# NOTES — HSTS (Strict-Transport-Security)

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Коммит (SHA) | Дата | Дата обращения |
|---|---|---|---|---|---|---|
| en | <https://github.com/mdn/content/blob/main/files/en-us/web/http/reference/headers/strict-transport-security/index.md@bb5ced11c285b1039e5ee64484ca5609e45a2e93> | MDN Web Docs (Mozilla Contributors), CC-BY-SA 2.5+ | CC-BY-SA 2.5+ (<https://creativecommons.org/licenses/by-sa/2.5/>) | bb5ced11 (mdn/content, 2026-11-25) | 2026-11-25 |
| ru | <https://github.com/mdn/translated-content/blob/main/files/ru/web/http/guides/strict-transport-security/index.md@55149d6ef1b1c2128d742f78841b75ac57a62612> | MDN Web Docs (русский перевод), CC-BY-SA 2.5+ | CC-BY-SA 2.5+ | 55149d6ef1 (mdn/translated-content, 2026-11-25) | 2026-11-25 |

Лицензия подтверждена по странице <https://developer.mozilla.org/en-US/docs/MDN/Writing_guidelines/Attrib_copyright_license>: «Content available under the terms of the Creative Commons Attribution-ShareAlike license (CC-BY-SA), v2.5 or any later version.»

## Способ верификации

Обе версии взяты как копии из конкретных коммитов git-репозиториев mdn/content и mdn/translated-content.
Побайтовые копии файлов `en.md`/`ru.md` соответствуют этим коммитам.

- `check_pair.sh` не применим напрямую к live-URL, так как живая страница обновилась после фиксации коммита; вместо этого — проверка через raw-ссылку на файл в коммите.

## Совпадение пар

en: 10125 байт, 178 строк, слов~1349; ru: 8211 байт, 90 строк, слов~609.  
строк ru, дословно совпадающих с en: 55 из 90

Структура разделов сопоставляется по Markdown (`##`):

| # | Раздел en | Раздел ru | Примечание |
|---|---|---|---|
| 1 | Syntax → Syntax | ## Syntax | синтаксис заголовка HSTS идентичен |
| 2 | Directives → Директивы | ## Директивы | переведено |
| 3 | Description → Описание | отсутствует как отдельный раздел | RU пропускает весь блок описания (строки 40–98 en), переходя сразу от директив к примерам. Это сокращение русского перевода. |
| 3a | Expiration → Пример сценария | Отсутствует | EN содержит подразделы Expiration, Subdomains, Insecure HTTP requests, Example scenario; RU их пропускает |
| 3b | Subdomains → Как ведёт себя браузер | Пропущено в RU | |
| 3c | Insecure HTTP requests → отсутствует | Пропущено в RU | |
| 4 | Examples → Пример | Переведена часть примеров (максимальное значение max-age) | |
| 5 | Specifications → Спецификации | ## Спецификации | пусто / шаблон {{Specifications}} |
| 6 | Browser compatibility → Совместимость | ## Совместимость с браузерами | {{Compat}} |
| 7 | See also → Смотрите также | ## Смотрите также | ссылки переведены частично |

Замечания:
- `{{Glossary(...)}}` и `{{Specifications}}`, `{{Compat}}` — метки Markdown MDN; они существуют в обоих файлах (это вики-разметка самого MDN), а не добавлены переводчиком.
- `саб-домен` в русском тексте — калька; канон термина в глоссарии — «поддомен».
- RU имеет дополнительную строку `Forbidden request header` в таблице свойств (добавлена переводчиком для полноты).
- В RU пропущена директива `includeSubDomains` из примера команды (строка 26: en `...; includeSubDomains; preload` vs ru `...; preload`).
- Англоязычная версия содержит дополнительные блоки [!NOTE], подразделы Expiration/Subdomains/Insecure HTTP requests, которые в русской версии отсутствуют (перевод укорочен).

## Трудные места

- id: NM-01 | ожидание: не-перевод | описание: **«man-in-the-middle attack»** — переведено как «атаки посредников» без аббревиатуры MITM; в глоссарии аббревиатура помечена «не переводить», но сама фраза дана развёрнуто. В некоторых местах контекста русскому переводчику пришлось отказаться от аббревиатуры из-за отсутствия её русского аналога.
- id: NM-02 | ожидание: не-перевод | описание: **Модальность**: `should only be accessed using HTTPS` → «доступ … должен быть осуществлён только посредством HTTPS». `should` переведён как `должен` — усиление по отношению к оригиналу (`should` ≈ SHOULD = рекомендация). Критический момент модальности.
- id: NM-03 | ожидание: перевод | описание: **ignore vs игнорируется**: `is ignored by the browser` → «игнорируется браузером» — корректно, технический смысл сохраняется.
- id: NM-04 | ожидание: перевод | описание: **preload service**: название оставлено латиницей с пояснением.

## Что должен сохранить перевод

```invariants
https://hacks.mozilla.org/2010/08/firefox-4-http-strict-transport-security-force-https/
{{Glossary("Response header")}}
https://www.chromium.org/hsts
<table class="properties">
Strict-Transport-Security
https://hstspreload.org/
max-age=<expire-time>
{{Glossary("HSTS")}}
{{optional_inline}}
{{Specifications}}
includeSubDomains
<th scope="row">
{{Compat}}
31536000
</table>
</tbody>
<tbody>
[!NOTE]
</td>
</th>
</tr>
<td>
<tr>
```
