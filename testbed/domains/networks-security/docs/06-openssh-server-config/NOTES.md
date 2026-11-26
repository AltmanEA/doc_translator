# NOTES — OpenSSH server: sshd_config

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Ревизия (oldid) | Дата обращения |
|---|---|---|---|---|---|
| en | <https://wiki.archlinux.org/title/OpenSSH?oldid=890903> | ArchWiki, GFDL 1.3+ | GFDL 1.3+ (<https://www.gnu.org/copyleft/fdl.html>) | 890903 (2026-11-18) | 2026-11-25 |
| ru | <https://wiki.archlinux.org/wiki/OpenSSH_(Русский)?oldid=874876> | ArchWiki (рус.), GFDL 1.3+ | GFDL 1.3+ | 874876 (2026-05-15) | 2026-11-25 |

Лицензия подтверждена по футеру главной страницы ArchWiki: «Content is available under GNU Free Documentation License 1.3 or later».

## Способ верификации

- `check_segment.sh en.md source.en.txt` → segment: 64..361 из 1053 строк, CJK: 0, verdict: OK
- `check_segment.sh ru.md source.ru.txt` → segment: 61..241 из 831 строк, CJK: 0, verdict: OK
- `compare_pair.sh docs/06-openssh-server-config/` → verdict: OK

## Совпадение пар

en: 19997 байт, 299 строк, слов~2700; ru: 20236 байт, 182 строки, слов~1449.  
строк ru, дословно совпадающих с en: 100 из 182

Структура разделов сопоставляется по вики-разметке (`==` / `===`):

| # | Раздел en | Раздел ru | Примечание |
|---|---|---|---|
| 1 | Server usage → Сервер | == 1 == | == 1 == |
| 1a | Configuration → Настройка | === 1a === | === 1a === |
| 2 | Daemon management → Управление демоном | === 2 === | === 2 === |
| 2a | Socket activation → Активация сокета | === 2a === | в RU отсутствует после line 53; нет подраздела «Активация» как отдельного блока |
| 3 | Protection → Безопасность | === 3 === | === 3 === |
| 3a | Force public key auth → Вход только по открытому ключу | === 3a === | === 3a === |
| 3b | Two-factor auth → Двухфакторная аутентификация | === 3b === | === 3b === |
| 3c | Protecting against brute force → Защита от атак полным перебором | === 3c === | === 3c === |
| 3d | Limit root login → Ограничение входа суперпользователя | === 3d === | === 3d === |
| 3e | Locking authorized_keys → Защита authorized_keys | === 3e === | === 3e === |

**Отсутствует в русской версии**:
- SSH certificates (подразделы: CA key for infrastructure, Sign server host key, Configure sshd to use cert, Configure clients to trust CA, SSH user certificates, Certificate deployment automation) — 18 строк в en, 0 в ru.
- SSHFP record (Generate record entry, Client configuration, Generate SSHFP records, Manually retrieve from DNS) — 24 строки в en, 0 в ru.
- Subsection «Deny» и «Restrict» внутри Limit root login: в RU есть оба, но структура глубже.

Итого: EN имеет ~25 под-разделов (по `===`/`====`/`======`), RU — 12.

Замечания:
- В русской версии обнаружена опечатка: `отсустствуют` вместо «отсутствуют» (строка 23 оригинала). Не исправляем: ошибка переводчика, конвейер должен обнаружить.
- Активация сокетов описана более развёрнуто в русской версии с ссылками на русскоязычные аналоги.

## Трудные места

1. **Host key vs open key**: `public and private host keys` → «пары открытых и закрытых ключей». Термин «ключ» многозначен: host key = ключ хоста, а не просто «ключ доступа». В контексте `authorized_keys` это криптографический ключ.
2. **Brute force attack**: «атаки полным перебором» — правильный технический термин. Также в глоссарии.
3. **Denial of service / DoS**: «отказ в обслуживании (denial of service)» — дано с пояснением. Верно.
4. **Socket activation**: «активация сокета» — калька, но общепринятый термин systemd. В глоссарии.
5. **Daemon**: «демон SSH» — единственно верный перевод daemon в UNIX-контексте.
6. **Listen to a port**: `can listen to multiple ports` → «может прослушивать несколько портов». Глоссарий предостерегает от «слушать порт»; здесь «прослушивать» допустимо, идеал — «принимать соединения на нескольких портах».

## Что должен сохранить перевод

- Строки конфигурации `sshd_config`: `AllowUsers ...`, `AllowGroups ...`, `Banner /etc/issue`, `HostKey ...`, `Port 39901`, `PasswordAuthentication no`.
- Путь `/etc/ssh/sshd_config` — ни символ не менять.
- Файлы `/etc/ssh/ssh_host_rsa_key`, `authorized_keys`, `/etc/services`, `/etc/issue`.
- Команды: `sshd -t`, `ssh-keygen -A`.
- Юниты systemd: `sshd.service`, `sshd.socket`, `sshd@.service`.
- Порты: 22, 39901, 80, 443, 8008, 8080, 631.
- Алгоритмы: `dsa, rsa, ecdsa, ed25519`.
