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

- id: NM-01 | ожидание: не-перевод | описание: **CIDR notation**: «CIDR-нотация» — аббревиатура не переводится; слово «нотация» добавлено для ясности. В коде команды остаётся `address/prefix_len` — латиница.
- id: NM-02 | ожидание: не-перевод | описание: **prefix length vs prefix_len**: команда использует `prefix_len` (подчёркивание); описание говорит «длина префикса». Глоссарий фиксирует оба варианта.
- id: NM-03 | ожидание: перевод | описание: **Broadcast address**: «широковещательный адрес» — единственный технически верный перевод, НЕ «многоадресный» (multicast).
- id: NM-04 | ожидание: перевод | описание: **Default gateway**: «шлюз по умолчанию» — стандартный термин. НЕ «шлюз default».
- id: NM-05 | ожидание: перевод | описание: **Routing table**: «таблица маршрутизации» — верно. Омоним с «таблица правил» в iptables/nftables (разделы 03–04).
- id: NM-06 | ожидание: не-перевод | описание: **SLAAC**: Stateless Address Autoconfiguration; в английском есть placeholder `[Expansion¦Explain SLAAC]`, русский перевод его пропустил.

## Что должен сохранить перевод

```invariants
{{hc|$ file /sys/class/net/*|
/sys/class/net/enp0s20f0u4u1: symbolic link to ../../devices/pci0000:00/0000:00:14.0/usb2/2-4/2-4.1/2-4.1:1.0/net/enp0s20f0u4u1
/sys/class/net/enp0s31f6:     symbolic link to ../../devices/pci0000:00/0000:00:1f.6/net/enp0s31f6
/sys/class/net/lo:            symbolic link to ../../devices/virtual/net/lo
/sys/class/net/wlp4s0:        symbolic link to ../../devices/pci0000:00/0000:00:1c.6/0000:04:00.0/net/wlp4s0
}}
{{hc|$ ip link show dev enp2s0|
2: enp2s0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc pfifo_fast master br0 state DOWN mode DEFAULT qlen 1000
...
}}
{{hc|/etc/udev/rules.d/10-network.rules|2=
SUBSYSTEM=="net", DEVPATH=="/devices/pci*/*1c.0/*/net/*", NAME="net1"
}}
{{hc|/etc/systemd/network/20-net2.link|2=
[Match]
Property=ID_VENDOR_ID=12ab ID_MODEL_ID=3cd4

[Link]
Name=net2
}}
{{hc|/etc/systemd/network/10-net0.link|2=
[Match]
PermanentMACAddress=aa:bb:cc:dd:ee:ff

[Link]
Name=net0
}}
{{hc|/etc/systemd/network/30-mtu.link|2=
[Match]
Type=wlan

[Link]
MTUBytes=1500
TransmitQueueLength=2000
}}
https://dougvitale.wordpress.com/2011/12/21/deprecated-linux-networking-commands-and-their-replacements/
{{hc|/etc/systemd/network/99-default.link.d/traditional-naming.conf|2=
[Link]
NamePolicy=keep kernel
}}
{{hc|/etc/systemd/network/10-net1.link|2=
[Match]
Path=pci-0000:01:00.0

[Link]
Name=net1
}}
https://web.archive.org/web/20131231103723/https://01.org/jira/browse/CM-63}}
https://archlinux.org/news/deprecation-of-net-tools/
https://github.com/systemd/systemd/issues/26601
https://github.com/systemd/systemd/issues/481}}
https://systemd.io/PREDICTABLE_INTERFACE_NAMES/
{{ic|udevadm --debug test /sys/class/net/*}}
{{ic|<BROADCAST,MULTICAST,UP,LOWER_UP>}}
{{ic|"/devices/pci*/*1c.0/*/net/en*"}}
{{man|7|systemd.net-naming-scheme}}
{{G|{{AUR|wpa_supplicant_gui}}
{{ic|TransmitQueueLength}}
https://jodies.de/ipcalc
{{G|{{man|1|connmanctl}}
{{G|{{man|1|networkctl}}
{{ic|ls /sys/class/net}}
{{man|5|systemd.netdev}}
{{Y|{{man|1|wifi-menu}}
{{ic|/etc/resolv.conf}}
{{Pkg|wpa_supplicant}}
{{ic|/sys/class/net/}}
{{ic|1=net.ifnames=0}}
{{ic|99-default.link}}
{{man|5|machine-info}}
{{man|5|systemd.link}}
{{G|{{AUR|dhcpcd-ui}}
{{G|{{man|8|wpa_cli}}
{{ic|net_setup_link}}
{{man|1|hostnamectl}}
{{G|{{man|1|netctl}}
{{Pkg|modemmanager}}
{{ic|/etc/hostname}}
{{man|8|ip-address}}
{{G|{{man|1|iwctl}}
{{G|{{man|1|nmcli}}
{{G|{{man|1|nmtui}}
{{G|{{Pkg|dhcpcd}}
{{ic|nmb.service}}
{{man|1|hostname}}
{{man|5|hostname}}
{{man|7|hostname}}
{{man|8|ip-route}}
{{G|{{AUR|iwgtk}}
{{Pkg|inetutils}}
{{ic|/etc/hosts}}
{{ic|NamePolicy}}
{{ic|state DOWN}}
{{man|8|ip-link}}
ip -6 route show
{{Pkg|dhclient}}
{{Pkg|iproute2}}
ip address show
{{ic|MTUBytes}}
{{man|5|hosts}}
{{ic|DEVPATH}}
{{ic|default}}
{{ic|ip link}}
ip route show
{{ic|enp2s0}}
{{ic|iw dev}}
{{Pkg|base}}
{{ic|wifi0}}
{{ic|wifi1}}
{{man|8|ip}}
broadcast +
{{Pkg|iwd}}
{{Pkg|ppp}}
{{ic|Path}}
{{ic|eth0}}
{{ic|net1}}
{{ic|net}}
{{ic|nmb}}
{{ic|UP}}
{{ic|en}}
{{ic|ip}}
{{ic|lo}}
{{ic|wl}}
{{ic|ww}}
{{ic|+}}
</sup>
<sup>
```
