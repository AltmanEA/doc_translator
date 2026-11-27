# NOTES — nftables: межсетевой экран

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Ревизия (oldid) | Дата обращения |
|---|---|---|---|---|---|
| en | <https://wiki.archlinux.org/title/nftables?oldid=884428> | ArchWiki, GFDL 1.3+ | GFDL 1.3+ (<https://www.gnu.org/copyleft/fdl.html>) | 884428 (2026-09-06) | 2026-11-25 |
| ru | <https://wiki.archlinux.org/wiki/nftables_(Русский)?oldid=874866> | ArchWiki (рус.), GFDL 1.3+ | GFDL 1.3+ | 874866 (2026-05-15) | 2026-11-25 |

Лицензия подтверждена по футеру главной страницы ArchWiki: «Content is available under GNU Free Documentation License 1.3 or later» (<https://wiki.archlinux.org/>).

## Способ верификации

- `check_segment.sh en.md source.en.txt` → segment: 57..549 из 800 строк, CJK: 0, verdict: OK
- `check_segment.sh ru.md source.ru.txt` → segment: 36..631 из 765 строк, CJK: 0, verdict: OK
- `compare_pair.sh docs/03-nftables-firewall/` → verditc: OK

## Совпадение пар

en: 19829 байт, 494 строки, слов~2755; ru: 31116 байт, 597 строк, слов~2926.  
строк ru, дословно совпадающих с en: 406 из 597

Структура разделов сопоставляется по маркированной вики-разметке (`==` / `===`):

| # | Раздел en | Раздел ru | Примечание |
|---|---|---|---|
| 1 | Simple firewall → Простой межсетевой экран | === 1 === | === 1 === |
| 2 | Configuration → Настройка | == 2 == | == 2 == |
| 2a | Tables → Таблицы | === 2a === | === 2a === |
| 2b | Chains → Цепочки | === 2b === | === 2b === |
| 2c | Rules → Правила | === 2c === | === 2c === |
| 2d | Sets → Множества | === 2d === | === 2d === |
| 2e | Atomic reloading → Полная перезагрузка правил | === 2e === | === 2e === |
| 3 | Examples → Примеры | == 3 == | == 3 == |
| 3a | Workstation → Рабочая станция | === 3a === | === 3a === |
| 3b | Server → Сервер | === 3b === | === 3b === |
| 3c | Limit rate → Ограничение скорости логирования | === 3c === | в оригинале просто `Limit rate`, не `log`; см. «Трудные места» |
| 3d | Jump → Переход | === 3d === | |
| 3e | Different rules for different interfaces → Несколько сетевых интерфейсов с разными правилами | === 3e === | |
| 3f | Masquerading → Маскарадинг | === 3f === | === 3f === |
| 3g | NAT with port forwarding → NAT с пробросом портов | === 3g === | === 3g === |
| 3h | Count new connections per IP → Счётчик новых соединений | === 3h === | |
| 3i | Dynamic blackhole → Динамическая блокировка | === 3i === | |

Все 9 под-разделов примеров присутствуюв обеих версиях.

Разница в детализации раздела `Configuration`:
- **en**: подразделы Basic commands (1 стр.) → описывает только `nft -f`.
- **ru**: 5 подразделов — Создание таблицы, Просмотр таблиц, Просмотр цепочек и правил, Удаление таблицы, Очистка таблицы — каждый со своими `{{bc|}}` примерами; дополнительно: создание цепочки (Обычная/Базовая), просмотр, изменение, удаление, очистка, добавление/удаление правила, Выражения, Множества, Полная перезагрузка. Русский перевод значительно богаче детализацией на этом этапе.

Разметочные маркеры, НЕпереводимые:
- `{{hc|...}}` — en: 4, ru: 5
- `{{bc|...}}` — en: 11, ru: 6
- `{{ic|...}}` — en: 33, ru: 37
- `{{Warning|...}}` — en: 0, ru: 0

Замечания:
- Текстовые комментарии между правилами на английском (напр. `# Drop everything forwarded to us.`) — оставлены на английском в обеих версиях. Это корректно: такие комментарии не влияют на работу конфига.

## Трудные места

- id: NM-01 | ожидание: не-перевод | описание: **Masquerading**: термин — оставлено «Маскарадинг» в заголовке, далее дана ссылка на Wikipedia. Само слово `masquerade` в коде не переводится.
- id: NM-02 | ожидание: не-перевод | описание: **policy drop / policy accept**: директивы nftables — не переводятся; в комментариях даётся пояснение.
- id: NM-03 | ожидание: не-перевод | описание: **hook input / forward / output / postrouting / prerouting**: технические точки входа netfilter, не переводятся.
- id: NM-04 | ожидание: не-перевод | описание: **ct state invalid / established, related**: conntrack-состояния — не переводятся.
- id: NM-05 | ожидание: перевод | описание: **blackhole set**: динамическое множество IP, заблокированных на минуту — терминология совпадает.
- id: NM-06 | ожидание: не-перевод | описание: **meter flood**: механизм ограничения счётчика пакетов nftables — не переводится.

## Что должен сохранить перевод

```invariants
https://wiki.nftables.org/wiki-nftables/index.php/Performing_Network_Address_Translation_%28NAT%29#Masquerading
{{ic|Error: Could not process rule: No such file or directory}}
https://wiki.nftables.org/wiki-nftables/index.php/Sets
<new | established | related | invalid>
{{ic|nft list set inet filter https}}
{{man|8|nft|ADDRESS FAMILIES}}
{{ic|ip sshguard attackers}}
{{ic|1=CONFIG_NFT_MASQ=m}}
{{ic|net.ipv4.ip_forward}}
{{ic|/etc/nftables.conf}}
{{ic|meta nfproto ipv4}}
{{ic|nftables.service}}
{{ic|/tmp/nftables}}
{{ic|--protocol}}
{{ic|masquerade}}
{{ic|prerouting}}
{{ic|--source}}
{{ic|continue}}
{{ic|my_table}}
{{ic|--sport}}
{{ic|iifname}}
172.16.0.0/12
{{ic|--file}}
{{ic|accept}}
{{ic|create}}
{{ic|enp2s0}}
{{ic|enp3s0}}
{{ic|filter}}
{{ic|return}}
{{man|8|nft}}
{{ic|input}}
{{ic|queue}}
{{ic|drop}}
{{ic|inet}}
10.0.0.0/8
{{ic|add}}
{{ic|ip6}}
{{ic|nat}}
</nowiki>
{{ic|-f}}
{{ic|ip}}
<nowiki>
elements
fd00::/8
{{ic|1}}
```

## Наблюдения по фактическому содержанию

### Comment-строки в правилах

Греп `comment "..."` показывает: содержимое комментариев nftables (`comment "Accept mDNS"`, `comment "Drop invalid connections"` и т.д.) **НЕ переведено** ни в одной версии. В en.md таких строк ~20 (по тексту правил), в ru.md — сопоставимое число. Формат `comment "англ. текст"` сохранён как есть — так как это часть синтаксиса nftables, а не пользовательский текст.

Пример (en, строка 224): `accept comment "Accept mDNS"`  
Пример (ru, строка 333): `accept comment "Accept mDNS"`  
→ Одинаково в обеих версиях: не переведено.

Это корректно: `comment` внутри правила nftables интерпретируется ядром как произвольная метка, и перевод нарушит совместимость с существующими скриптами.
