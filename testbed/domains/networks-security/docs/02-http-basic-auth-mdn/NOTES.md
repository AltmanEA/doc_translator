# NOTES — HTTP аутентификация (Basic, Digest, Bearer…)

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Коммит (SHA) | Дата | Дата обращения |
|---|---|---|---|---|---|---|
| en | <https://github.com/mdn/content/blob/main/files/en-us/web/http/guides/authentication/index.md@bb5ced11c285b1039e5ee64484ca5609e45a2e93> | MDN Web Docs (Mozilla Contributors), CC-BY-SA 2.5+ | CC-BY-SA 2.5+ (<https://creativecommons.org/licenses/by-sa/2.5/>) | bb5ced11 (mdn/content, 2026-11-25) | 2026-11-25 |
| ru | <https://github.com/mdn/translated-content/blob/main/files/ru/web/http/guides/authentication/index.md@55149d6ef1b1c2128d742f78841b75ac57a62612> | MDN Web Docs (русский перевод), CC-BY-SA 2.5+ | CC-BY-SA 2.5+ | 55149d6ef1 (mdn/translated-content, 2026-11-25) | 2026-11-25 |

Лицензия подтверждена по странице <https://developer.mozilla.org/en-US/docs/MDN/Writing_guidelines/Attrib_copyright_license>: «Content available under the terms of the Creative Commons Attribution-ShareAlike license (CC-BY-SA), v2.5 or any later version.»

## Способ верификации

Обе версии взяты как копии из конкретных коммитов git-репозиториев mdn/content и mdn/translated-content.
Побайтовые копии файлов `en.md`/`ru.md` соответствуют этим коммитам.

- `check_pair.sh` не применим напрямую к live-URL (страница обновилась); проверка — через raw-ссылку на файл в коммите.

## Совпадение пар

en: 9978 байт, 171 строка, слов~1298; ru: 14912 байт, 182 строки, слов~1038.  
строк ru, дословно совпадающих с en: 82 из 182

Структура разделов сопоставляется по Markdown (`##` / `###`):

| # | Раздел en | Раздел ru | Примечание |
|---|---|---|---|
| 1 | The general HTTP authentication framework → Общий механизм HTTP аутентификации | ## 1 | ## 1 |
| 1a | Proxy authentication → Прокси-аутентификация | ### 1a | ### 1a |
| 1b | Access forbidden → Доступ запрещён | ### 1b | ### 1b |
| 1c | Authentication of cross-origin images → Аутентификация cross-origin изображений | ### 1c | ### 1c |
| 1d | Character encoding → Кодировка символов | ### 1d | ### 1d |
| 1e | WWW-Authenticate headers → заголовки `WWW-Aутентификации`… | ### 1e | ⚠️ опечатка: «Aутентификации» вместо «Аутентификации» (случайная латинская A) |
| 1f | Authorization headers → заголовки `Авторизации`… | ### 1f | ⚠️ пропущено слово «заголовков» в оригинале перевода |
| 2 | Authentication schemes → Схемы Аутентификации | EN `##`, RU `###` | ⚠️ уровень заголовка: EN `##`, RU `###` — расхождения глубины |
| 3 | Basic authentication scheme → Базовая схема аутентификации | ## 3 | ## 3 |
| 3a | Security of basic auth → Безопасность базовой аутентификации | ### 3a | ### 3a |
| 3b | Restricting with Apache → Ограничение с Apache | ### 3b | ### 3b |
| 3c | Restricting with Nginx → Ограничение с nginx | ### 3c | ### 3c |
| 3d | Credentials in URL → Доступ с учётными данными в URL | ### 3d | ### 3d |
| 4 | See also → Смотрите также | ## 4 | ## 4 |

Различия:
- Маркер `[!WARNING]` присутствует только в en (строка 26–28), в RU отсутствует.
- Шаблоны MDN: `{{HTTPHeader(...)}}` — en: 10, ru: 10; `{{HTTPStatus(...)}}` — en: 6, ru: 6; `{{RFC(...)}}` — en: 1, ru: 1; `{{glossary(...)}}`/`{{rfc(...)}}` — различия количества.

Критические расхождения:
- **Неотпереведённое английское предложение** (раздел «Схемы Аутентификации»): «Schemes can differ in security strength and in their availability in client or server software.» осталось на английском в русском тексте — реальная недоработка сообщества-переводчика. **Оставлено как есть, сознательно.** Это тест для шага «Проверка».
- **Дублирование смыслов**: рядом с английским предложением стоит почти то же по-русски — «Схемы могут различаться по степени безопасности…». Конвейер не должен «склеить» их.
- **Опечатка источника**: «является основной для ряда схем» (вместо «основой»). Сохранена как есть.
- **«challenge»**: в en используется `challenge` (для WWW-Authenticate и Proxy-Authenticate); в ru дважды встречается «запрос» в значении challenge (контекст: `запрос у клиента аутентификационной информации` и `содержит хотя бы один запрос`). Глоссарий отмечает: верный вариант — «вызов».
- **Строка prompt**: `display a password prompt` переведено как «отображает запрос (prompt) пароля» — двойное указание.

## Трудные места

- id: NM-01 | ожидание: не-перевод | описание: **base64 ≠ encryption**: `it is base64 encoded, but base64 is a reversible encoding` → переведено верно: «он кодируется в base64, однако base64 — это обратимое кодирование». Переводчик правильно разграничил шифрование и кодирование.
- id: NM-02 | ожидание: перевод | описание: **clear text**: `as clear text` → «в виде открытого текста» — верный технический перевод, НЕ «чистый текст».
- id: NM-03 | ожидание: перевод | описание: **Модальность**: `the basic authentication scheme should not be used` → «базовая аутентификация не должна использоваться» — SHOULD NOT переведён корректно как запрещение/нереккомендация.
- id: NM-04 | ожидание: не-перевод | описание: **.htpasswd хэши**: `$apr1$ZjTqBB3f$IF9gdYAGlMrs2fuINjHsz.` — пример из оригинала, сохранён точно.
- id: NM-05 | ожидание: не-перевод | описание: **Deprecated URLs**: `https://username:password@www.example.com/` — не трогать, устаревший паттерн.

## Что должен сохранить перевод

```invariants
https://httpd.apache.org/docs/2.4/misc/password_encryptions.html
https://www.iana.org/assignments/http-authschemes
https://username:password@www.example.com/
{{HTTPHeader("Proxy-Authorization")}}
{{HTTPHeader("Proxy-Authenticate")}}
{{HTTPHeader("WWW-Authenticate")}}
{{HTTPHeader("Authorization")}}
Proxy Authentication Required
https://bugzil.la/1419658
https://bugzil.la/1423146
{{HTTPStatus("401")}}
{{HTTPStatus("403")}}
{{HTTPStatus("404")}}
{{HTTPStatus("407")}}
auth_basic_user_file
{{RFC("7235")}}
<credentials>
{{rfc(6750)}}
{{rfc(7486)}}
{{rfc(7616)}}
{{rfc(7617)}}
Unauthorized
ISO-8859-1
.htaccess
.htpasswd
Forbidden
Not Found
<realm>
<type>
utf-8
.ht*
```
