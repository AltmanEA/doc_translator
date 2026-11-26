# NOTES — отладка прошивки через Serial Console / Debugging fundamentals

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://raw.githubusercontent.com/arduino/docs-content/main/content/learn/02.microcontrollers/04.debugging/debugging.md> | José Bagur, Taddy Chung (оригинал), Arduino docs-content, ветка `main` | CC BY-SA 4.0 (Arduino Documentation License) | 2026-11-25 |
| ru | **отсутствует** | — | — | — |

**Статус:** `status: no-reference (en)`. Официального переведённого документа не существует. Ранее существовавший `ru.md` был пересказом страницы lesson.iarduino.ru/learn/microcontrollers/debugging (рендер-копия без проверяемого raw-источника), забракован и удалён.

## Проверка источника

Файл `en.md` — побайтовая копия raw-источника (check_pair.sh → OK). Фиксация trailing newline: исходный raw-файл оканчивается без `\n`, локальная копия скопирована идентично.

## Трудные места

**Инструменты отладки:** ICE (In-Circuit Emulator) — внутрисхемный эмулятор, ICD (In-Circuit Debugger) — внутрисхемный отладчик. Терминология различается в зависимости от эпохи и вендора: JTAG, SWD, CMSIS-DAP — не переводить.

**Ключевые техники отладки:** Trace code → трассировочный код, «Dump into array» → сброс данных в массив, GPIO (General Purpose Input/Output) → пины общего назначения. Эти технические термины важны, так как упоминаются и в других контекстах.

**Ссылки и атрибуты изображений:** Формат `![description](url)` должен сохраняться. Alt-текст (описание на английском) часто содержит важную контекстуальную информацию (например, `A digital multimeter.`). При переводе alt-текста нужно сохранить смысл, но URL оставить без изменений.

**Источники Wikimedia Commons:** В английском оригинале присутствует несколько изображений из Wikimedia Commons с указанием авторов и лицензий (CC BY-SA 3.0, CC BY-SA 2.0/public domain). Названия авторов (Binarysequence, oomlout, Dave Jones from Australia, SparkFun Electronics, Alexander Neumann, SEGGER Microcontroller GmbH & Co) и ссылки на лицензии **не переводить**.

**Рефераты и литература:** `[1] P. Koopman, Better Embedded System Software` и т.д. — библиографические ссылки не переводить, включая имена авторов (Koopman, Agans, Barr, Massa, Valvano).

**Названия инструментов:** DMM (Digital Multimeter), SDR (Software-Defined Radio), GQRX, AirSpy, CubicSDR, Segger J-Link EDU, Atmel-ICE, TRACE32 Lauterbach, Tinkercad Circuits — названия программ и аппаратных средств не переводить.

## Что должен сохранить перевод

1. Все имена регистров микроконтроллеров (`MCUSR`, `WDTCSR`, `TWCR`, `ADCSRA`, `ADMUX`, `UCSR0B`, `MCUCR`) — точно.
2. Имена функций Arduino: `Serial.begin()`, `Serial.print()`, `Serial.println()`, `digitalWrite()`, `analogRead()`, `delay()`, `pinMode()`, `analogReference()`, `exit()`, `wdt_reset()` — не переводить.
3. Константы макроса `F()`, маркеры флеш-памяти `Serial.println(F("..."))` — формат не менять.
4. Размеры буферов отладки: `DUMP_BUFFER_SIZE 32`.
5. Частоты последовательной передачи: `9600`, `57600`.
6. Имена пинов: `LED_BUILTIN`, `A4`, `A5`, `A0`, пин 12, пин 8.
7. URL всех внешних ресурсов: даташиты, tutorials Arduino, внешние статьи Fluke, Tektronix, Saleae, Gammon.
8. Библиографические ссылки `[1]`–`[4]` и их URL.
9. Атрибуты атрибуции изображений Wikimedia Commons (автор + ссылка на лицензию).
10. Текст скетча — полностью на C++/Arduino, не переводить.
