# NOTES — IP-адресация и маршрутизация (iproute2, DHCP)

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Ревизия (oldid) | Дата обращения |
|---|---|---|---|---|---|
| en | <https://wiki.archlinux.org/title/Network_configuration?oldid=884253> | ArchWiki, GFDL 1.3+ | GFDL 1.3+ (<https://www.gnu.org/copyleft/fdl.html>) | 884253 (2026-09-03) | 2026-11-25 |
| ru | <https://wiki.archlinux.org/wiki/Network_configuration_(Русский)?oldid=843327> | ArchWiki (рус.), GFDL 1.3+ | GFDL 1.3+ | 843327 (2025-08-11) | 2026-11-25 |

Лицензия подтверждена по футеру главной страницы ArchWiki: «Content is available under GNU Free Documentation License 1.3 or later».

## Способ верификации

- `check_segment.sh en.md source.en.txt` → segment: 69..391 из 535 строк, CJK: 0, verdict: OK
- `check_segment.sh ru.md source.ru.txt` → segment: 63..368 из 535 строк, CJK: 0, verdict: OK
- `compare_pair.sh docs/07-ip-addressing-routing/` → verdict: OK

## Совпадение пар

en: 18071 байт, 324 строки, слов~2188; ru: 26985 байт, 307 строк, слов~1888.  
строк ru, дословно совпадающих с en: 183 из 307

Структура разделов сопоставляется по вики-разметке (`==` / `===`):

| # | Раздел en | Раздел ru | Примечание |
|---|---|---|---|
| 1 | Manual → Вручную | === 1 === | === 1 === |
| 1a | iproute2 → iproute2 | ==== 1a ==== | ==== 1a ==== |
| 1b | Static IP address → Статический IP-адрес | ==== 1b ==== | ==== 1b ==== |
| 1c | IP addresses → IP-адреса | ==== 1c ==== | ==== 1c ==== |
| 1d | Routing table → Таблицы маршрутизации | ==== 1d ==== | ==== 1d ==== |
| 2 | Automatic → Автоматически | === 2 === | === 2 === |
| 2a | Network managers → Сетевые менеджеры | === 2a === | в RU вместо `===` — `=== Сетевые менеджеры ===`, нет подраздела |
| 3 | Network interfaces → Сетевые интерфейсы | == 3 == | == 3 == |
| 3a | Listing network interfaces → Обнаружение сетевых интерфейсов | === 3a === | === 3a === |
| 3b | Enabling and disabling → Включение и отключение | === 3b === | === 3b === |
| 3c | Change interface name → Смена имени интерфейса | === 3c === | === 3c === |
| 3d | Revert to traditional names → Традиционные названия | === 3d === | === 3d === |
| 3e | Set MTU and queue length → Установка MTU и длины очереди | === 3e === | === 3e === |
| 4 | Set the hostname → Имя хоста | == 4 == | == 4 == |
| 4a | Local network hostname resolution → Разрешение имён в локальной сети | === 4a === | === 4a === |

Отличие: EN имеет подраздел `{Expansion|Explain SLAAC}` после раздела IP-адресации, которого **нет** в русской версии (статья короче). Также EN содержит больше мета-комментариев через шаблоны `{Style|...}`, которые переведены частично.

Замечания:
- Большая часть файла — команды `ip address` и `ip route`, которые идентичны в обеих версиях. Командные строки составляют подавляющую долю идентичных строк (183 из 307).

## Трудные места

1. **CIDR notation**: «CIDR-нотация» — аббревиатура не переводится; слово «нотация» добавлено для ясности. В коде команды остаётся `address/prefix_len` — латиница.
2. **prefix length vs prefix_len**: команда использует `prefix_len` (подчёркивание); описание говорит «длина префикса». Глоссарий фиксирует оба варианта.
3. **Broadcast address**: «широковещательный адрес» — единственный технически верный перевод, НЕ «многоадресный» (multicast).
4. **Default gateway**: «шлюз по умолчанию» — стандартный термин. НЕ «шлюз default».
5. **Routing table**: «таблица маршрутизации» — верно. Омоним с «таблица правил» в iptables/nftables (разделы 03–04).
6. **SLAAC**: Stateless Address Autoconfiguration; в английском есть placeholder `[Expansion|Explain SLAAC]`, русский перевод его пропустил.

## Что должен сохранить перевод

- Команды: `ip address show`, `ip address add ...`, `ip address del ...`, `ip address flush dev ...`, `ip route show`, `ip route del ...`, `ip -6 route show`.
- Специальные символы: `broadcast +` (+ после адреса) — не удалять.
- CIDR-нотация: `address/prefix_len` — латиница, подчёркивания.
- URI ссылок: `https://jodies.de/ipcalc`, `https://wiki.archlinux.org/...`.
