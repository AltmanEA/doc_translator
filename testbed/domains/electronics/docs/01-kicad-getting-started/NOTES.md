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

**Единицы и номиналы:** Числовые параметры (до 32 слоёв меди, версия 7.0, 32 copper layers) — легко перепутать при замене формата чисел.

**Обозначения выводов и файловые расширения:** `.kicad_pro`, `.kicad_sch`, `.kicad_pcb` — не переводить. Путь `C:\Program Files\KiCad\7.0\share\kicad\template\` — идентификатор ОС.

**Аббревиатуры протоколов и проверок:** ERC (Electrical Rules Check → проверка электрических правил), DRC (Design Rules Check → проверка правил проектирования), SPICE — в русском тексте требуются расшифровки при первом упоминании. PCB → печатная плата (ПП), Gerber → Gerber (не переводится).

**Омонимы:**
- **схема** — schematic vs circuit diagram. В данном тексте consistently: схема = schematic (для KiCad), схема цепи = circuit.
- **цепь** — net (в контексте схемы) vs электрическая цепь (circuit). В KiCad terminology: `net` → «цепь» (обозначение цепи), `circuit` → «электрическая цепь».
- **проводник** — wire vs trace. На схеме это проводник (wire), на плате — дорожка (track). Переводчик различает контекст.
- **вывод** — pin (контакт символа) vs lead (вывод физического компонента) vs output (выходной сигнал). В тексте KiCad: pin symbol → контакт символа, pin physical component → вывод компонента.
- **плата** — PCB / board. ≠ просто «доска».

**Табличные значения:** Пути установки (`C:\Program Files\KiCad\7.0\share\kicad\template\`, Linux: `/usr/share/kicad/template/`) — не переводить.

## Что должен сохранить перевод

1. Все URL-адреса, пути файлов, расширения файлов — точно.
2. Все имена файлов проекта (`.kicad_pro`, `.kicad_sch`, `.kicad_pcb`).
3. Названия инструментов интерфейса KiCad (Project Manager, Schematic Editor, PCB Editor, Symbol Editor, Footprint Editor).
4. Названия кнопок меню (**File**, **New Project**, **Save**) и пути меню (**Preferences** → **Preferences** → **Common** → **Project Backup**).
5. Аббревиатуры технологий (ERC, DRC, PCB, SPICE, Gerber).
6. Имена библиотек символов (`Device`, `Power`).
7. Горячие клавиши (`F1`, `F2`, `A`, `W`, `P`, `L`, `M`, `R`, `Del`).
