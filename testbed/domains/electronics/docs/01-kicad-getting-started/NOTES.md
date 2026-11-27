# NOTES — руководство по началу работы с KiCad 7

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://raw.githubusercontent.com/kicad/kicad-doc/master/src/getting_started_in_kicad/getting_started_in_kicad.adoc> | Команда KiCad (Graham Keeth, Jon Evans, Glenn Peterson), kicad-doc, ветка `master` | GPL v3+ / CC-BY 3.0+ (двойная лицензия на документацию) | 2026-11-25 |
| ru | **отсутствует** | — | — | — |

**Статус:** `status: no-reference (en)`. Официального переведённого документа не существует. Ранее существовавший `ru.md` был пересказом страницы с docs.kicad.org (рендер-копия без проверяемого raw-источника), забракован и удалён.

## Проверка источника

Файл `en.md` — побайтовая копия raw-источника (check_pair.sh → OK).
Источник: KiCad kicad-doc, ветка `master`, asciidoc формат (knitr/AsciiDoc book).

## Трудные места

- id: NM-01 | ожидание: перевод | описание: **схема** — schematic vs circuit diagram. В данном тексте consistently: схема = schematic (для KiCad), схема цепи = circuit.
- id: NM-02 | ожидание: не-перевод | описание: **цепь** — net (в контексте схемы) vs электрическая цепь (circuit). В KiCad terminology: `net` → «цепь» (обозначение цепи), `circuit` → «электрическая цепь».
- id: NM-03 | ожидание: перевод | описание: **проводник** — wire vs trace. На схеме это проводник (wire), на плате — дорожка (track). Переводчик различает контекст.
- id: NM-04 | ожидание: перевод | описание: **вывод** — pin (контакт символа) vs lead (вывод физического компонента) vs output (выходной сигнал). В тексте KiCad: pin symbol → контакт символа, pin physical component → вывод компонента.
- id: NM-05 | ожидание: перевод | описание: **плата** — PCB / board. ≠ просто «доска».

## Что должен сохранить перевод

```invariants
http://ci.kicad-pcb.org/job/kicad-doxygen/ws/Documentation/doxygen/html/md_Documentation_development_stable-release-policy.html[KiCad
https://raw.githubusercontent.com/KiCad/kicad-source-mirror/master/eeschema/plugins/xsl_scripts/bom2csv.xsl
<make-schematic-components-with-quicklib,Making Schematic Components
With Quicklib>
<make-schematic-symbols-in-kicad,Make Schematic Symbols in KiCad>
<make-schematic-symbols-in-kicad,Making schematic symbols>
<make-component-footprints,Making component footprints>
<bus-connections-in-kicad,Bus Connections in KiCad>
http://webchat.freenode.net/?channels=kicad[#kicad
http://kicad.rohrbacher.net/quicklib.php[Quicklib
<forward-annotation-in-kicad,Forward Annotation>
http://downloads.kicad-pcb.org/windows/stable/
http://www.kicad-pcb.org/help/tutorials/[Watch
http://creativecommons.org/licenses/by/3.0/
http://downloads.kicad-pcb.org/osx/stable/
https://github.com/KiCad/kicad-i18n/issues
https://github.com/KiCad/kicad-doc/issues
http://www.gnu.org/licenses/gpl.html
C:\Program Files (x86)\KiCad\share\
http://www.kicad-pcb.org/download/
http://ftp.us.debian.org/debian/
https://bugs.launchpad.net/kicad
https://forum.kicad.info/[Visit
http://gskinner.com/RegExr/._
/usr/share/kicad/library/
http://docs.kicad-pcb.org
<installation directory>
c:\windows\notepad.exe
<myconn3,MYCONN3>
/usr/bin/gedit
.kicad_pcb
<user>
Device
Power
.dcm
.lib
Del
F1
L
```
