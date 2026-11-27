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

- id: NM-01 | ожидание: не-перевод | описание: **Инструменты отладки:** ICE (In-Circuit Emulator) — внутрисхемный эмулятор, ICD (In-Circuit Debugger) — внутрисхемный отладчик. Терминология различается в зависимости от эпохи и вендора: JTAG, SWD, CMSIS-DAP — не переводить.
- id: NM-02 | ожидание: перевод | описание: **Ключевые техники отладки:** Trace code → трассировочный код, «Dump into array» → сброс данных в массив, GPIO (General Purpose Input/Output) → пины общего назначения. Эти технические термины важны, так как упоминаются и в других контекстах.
- id: NM-03 | ожидание: не-перевод | описание: **Ссылки и атрибуты изображений:** Формат `![description](url)` должен сохраняться. Alt-текст (описание на английском) часто содержит важную контекстуальную информацию (например, `A digital multimeter.`). При переводе alt-текста нужно сохранить смысл, но URL оставить без изменений.
- id: NM-04 | ожидание: не-перевод | описание: **Источники Wikimedia Commons:** В английском оригинале присутствует несколько изображений из Wikimedia Commons с указанием авторов и лицензий (CC BY-SA 3.0, CC BY-SA 2.0/public domain). Названия авторов (Binarysequence, oomlout, Dave Jones from Australia, SparkFun Electronics, Alexander Neumann, SEGGER Microcontroller GmbH & Co) и ссылки на лицензии **не переводить**.
- id: NM-05 | ожидание: не-перевод | описание: **Рефераты и литература:** `[1] P. Koopman, Better Embedded System Software` и т.д. — библиографические ссылки не переводить, включая имена авторов (Koopman, Agans, Barr, Massa, Valvano).
- id: NM-06 | ожидание: не-перевод | описание: **Названия инструментов:** DMM (Digital Multimeter), SDR (Software-Defined Radio), GQRX, AirSpy, CubicSDR, Segger J-Link EDU, Atmel-ICE, TRACE32 Lauterbach, Tinkercad Circuits — названия программ и аппаратных средств не переводить.

## Что должен сохранить перевод

```invariants
https://store.arduino.cc/collections/boards/products/arduino-mkr-zero-i2s-bus-sd-for-sound-music-digital-audio-data
https://commons.wikimedia.org/wiki/File:Rigol_DS1054Z_Oscilloscope_Teardown_PCB_(15354160277
https://www.tek.com/en/documents/primer/what-spectrum-analyzer-and-why-do-you-need-one
https://www.fluke.com/en-us/learn/blog/electrical/what-is-a-digital-multimeter
https://commons.wikimedia.org/wiki/File:Microtek_8086_In-Circuit_Emulator.jpg
https://store.arduino.cc/collections/boards/products/arduino-mkr-wifi-1010
https://store.arduino.cc/products/arduino-mkr-wan-1300-lora-connectivity
https://articles.saleae.com/logic-analyzers/what-is-a-logic-analyzer
https://commons.wikimedia.org/wiki/File:8-Channel_-_51738307039.jpg
https://docs.arduino.cc/software/ide-v2/tutorials/ide-v2-debugger
https://docs.arduino.cc/tutorials/portenta-h7/lauterbach-debugger
https://spectrum.ieee.org/did-you-know-edison-coined-the-term-bug
https://commons.wikimedia.org/wiki/File:Hackrf-one-img_0004.jpg
https://docs.arduino.cc/tutorials/mkr-wifi-1010/mkr-jlink-setup
https://commons.wikimedia.org/wiki/File:Digital_Multimeter.jpg
https://commons.wikimedia.org/wiki/File:Segger_J-Link_EDU.jpg
https://store.arduino.cc/products/portenta-h7-lite-connected
https://store.arduino.cc/products/arduino-nano-33-ble-sense
https://docs.arduino.cc/tutorials/zero/debugging-with-zero
https://docs.arduino.cc/tutorials/mkr-wifi-1010/atmel-ice
https://store.arduino.cc/products/arduino-mkr-vidor-4000
https://store.arduino.cc/products/arduino-mkr-fox-1200
https://store.arduino.cc/products/arduino-mkr-gsm-1400
https://store.arduino.cc/products/arduino-mkr-wan-1310
https://store.arduino.cc/products/arduino-mkr-nb-1500
https://store.arduino.cc/products/arduino-nano-33-iot
https://www.tek.com/en/blog/what-is-an-oscilloscope
https://creativecommons.org/licenses/by-sa/2.0
https://creativecommons.org/licenses/by-sa/3.0
https://store.arduino.cc/products/arduino-zero
https://www.embedded.com/debugging-embedded-c/
https://www.tinkercad.com/learn/circuits
Serial.println(F("Code got here"))
https://greatscottgadgets.com/sdr/
https://www.arduino.cc/en/software
digitalWrite(LED_BUILTIN, HIGH)
http://debuggingrules.com/
https://www.arduino.cc/pro
digitalWrite(12, HIGH)
digitalWrite(12, LOW)
https://cubicsdr.com/
DUMP_BUFFER_SIZE 32
Serial.println(F())
https://airspy.com/
Serial.println()
https://gqrx.dk/
Serial.print()
myFunction()
<br />
9600
[1]
[4]
```
