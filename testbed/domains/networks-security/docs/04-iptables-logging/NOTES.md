# NOTES — iptables: журналирование

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Ревизия (oldid) | Дата обращения |
|---|---|---|---|---|---|
| en | <https://wiki.archlinux.org/title/Iptables?oldid=883016> | ArchWiki, GFDL 1.3+ | GFDL 1.3+ (<https://www.gnu.org/copyleft/fdl.html>) | 883016 (2026-08-09) | 2026-11-25 |
| ru | <https://wiki.archlinux.org/wiki/Iptables_(Русский)?oldid=874792> | ArchWiki (рус.), GFDL 1.3+ | GFDL 1.3+ | 874792 (2026-05-15) | 2026-11-25 |

Лицензия подтверждена по футеру главной страницы ArchWiki: «Content is available under GNU Free Documentation License 1.3 or later».

## Способ верификации

- `check_segment.sh en.md source.en.txt` → segment: 291..351 из 360 строк, CJK: 0, verdict: OK
- `check_segment.sh ru.md source.ru.txt` → segment: 271..329 из 338 строк, CJK: 0, verdict: OK
- `compare_pair.sh docs/04-iptables-logging/` → verdict: OK

## Совпадение пар

en: 2979 байт, 62 строки, слов~450; ru: 5247 байт, 60 строк, слов~410.  
строк ru, дословно совпадающих с en: 41 из 60

Структура разделов сопоставляется по вики-разметке (`==` / `===`):

| # | Раздел en | Раздел ru | Примечание |
|---|---|---|---|
| 1 | Guides → Руководства | === 1 === | === 1 === |
| 2 | Logging → Журналирование | == 2 == | == 2 == |
| 2a | Limiting log rate → Ограничение скорости логирования | === 2a === | === 2a === |
| 2b | Viewing logged packets → Просмотр логированных пакетов | === 2b === | === 2b === |
| 2c | syslog-ng → syslog-ng | === 2c === | не переведено (имя сервиса) |
| 2d | ulogd → ulogd | === 2d === | не переведено (имя сервиса) |

Все 4 под-раздела Logging присутствуют в обеих версиях.

Различия объёма: RU-версия длиннее за счёт более подробных пояснений команд и выводов. EN содержит один дополнительный пустой блок между руководствами и logging.

Замечания:
- В разделе `Guides` русской версии ссылка `[[Router]]` не переведена. Ошибка локализации wiki-ссылки, но нерелевантная для темы домена — статья на русском может отсутствовать.

## Трудные места

1. **target (LOG)**: `LOG target` → «цель LOG». Термин `target` в iptables означает действие правила; русский перевод дал «цель», что технически корректно. Контекстно — цель ≠ goal, нужно отличать от «цели злоумышленника».
2. **log (сущ.)**: «логированные пакеты» — правильнее «пакеты, добавленные в журнал»; калька с английского, но допустимо в контексте sysadmin.
3. **module**: `limit module` → «модуль {{ic|limit}}» — верно. Опция `m limit`, не переводится.
4. **lograte**: параметры `--limit 5/m --limit-burst 10` заданы числами, не переводятся.
5. **logdrop chain**: цепочка создана искусственно, name — идентификатор, не переводится.

## Что должен сохранить перевод

- Все команды: `iptables -N logdrop`, `iptables -A logdrop -m limit --limit 5/m --limit-burst 10 -j LOG`, `iptables -A logdrop -j DROP`, `iptables -A INPUT -m conntrack --ctstate INVALID -j logdrop`.
- `journalctl -k --grep="IN=.*OUT=.*"` — regex filter точно.
- `syslog-ng.conf` фильтры: `level(debug..emerg)` — точно.
- Путь `d_iptables { file("/var/log/iptables.log"); }` — точно.
