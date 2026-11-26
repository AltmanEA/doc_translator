# Manifest — домен «Электроника»

Пары документов `docs/NN-slug/` со сверкой en ↔ ru.

| NN | тема | язык | эталон | объём слов (проза) | источник | лицензия | трудные места |
|---|---|---|---|---|---|---|---|
| 01 | руководство по началу работы с KiCad 7 | en | kicad/kicad-doc (getting_started_in_kicad.adoc) | 10473 | https://github.com/kicad/kicad-doc/blob/master/src/getting_started_in_kicad/getting_started_in_kicad.adoc | двойная: GPL v3+ **или** CC BY 3.0+ (LICENSE.adoc репо — проверено raw) | .kicad_pro/.kicad_sch/.kicad_pcb, ERC/DRC, SPICE, layer names (Edge.Cuts, F.Cu), project-oriented workflow |
| 02 | Serial — последовательная связь Arduino | en | arduino/reference-en (Serial.adoc) | 612 | https://github.com/arduino/reference-en/blob/master/Language/Functions/Communication/Serial.adoc | не подтверждена (в репо LICENSE отсутствует; docs.arduino.cc недоступен для проверки — 403) | UART/USART/CDC, port pin mapping, baud rate, RX/TX polarity |
| 03 | analogRead() — чтение аналогового входа АЦП | en | arduino/reference-en (analogRead.adoc) | 569 | https://github.com/arduino/reference-en/blob/master/Language/Functions/Analog%20IO/analogRead.adoc | не подтверждена (см. 02) | 10-bit/12-bit/14-bit/16-bit resolution, per-board pin mappings, mV per unit |
| 04 | attachInterrupt() — внешние прерывания | en | arduino/reference-en (attachInterrupt.adoc) | 1101 | https://github.com/arduino/reference-en/blob/master/Language/Functions/External%20Interrupts/attachInterrupt.adoc | не подтверждена (см. 02) | digitalPinToInterrupt(), ISR limitations, full board interrupt map (30 rows) |
| 05 | Port Manipulation — управление регистрами портов Atmega | en | arduino/docs-content (PortManipulation/content.md, retired) | 1069 | https://github.com/arduino/docs-content/blob/main/content/retired/08.hacking/01.software/PortManipulation/content.md | не подтверждена (LICENSE в репо отсутствует) | DDRx/PORTx/PINx register pairs, bit constants Bxxxxxxx, |= operator, ATmega pin mapping |
| 06 | Взаимодействие с физическим миром: датчики и исполнительные механизмы | en | microsoft/IoT-For-Beginners (lesson 3) | ~2795 (prose) | https://github.com/microsoft/IoT-For-Beginners/blob/main/1-getting-started/lessons/3-sensors-and-actuators/README.md | MIT | GPIO pins (A0-A6, D0-D13), actuator types, PWM/ШИМ, MQ Telemetry Transport |
| 06 | Взаимодействие с физическим миром: датчики и исполнительные механизмы | ru | microsoft/IoT-For-Beginners (translations/ru, lesson 3) | ~2403 (prose) | https://github.com/microsoft/IoT-For-Beginners/blob/main/translations/ru/1-getting-started/lessons/3-sensors-and-actuators/README.md | MIT | те же; омоним «вывод (pin vs output)», транслитерации, битовые константы |
| 07 | отладка прошивки через Serial Console | en | arduino/docs-content (debugging.md) | 3929 | https://github.com/arduino/docs-content/blob/main/content/learn/02.microcontrollers/04.debugging/debugging.md | не подтверждена (см. 05) | ICE/ICD/JTAG/SWD, GPIO debugging, trace code, DMM/scope/SDR |
| 08 | Более глубокое погружение в IoT | en | microsoft/IoT-For-Beginners (lesson 2) | ~4328 (prose) | https://github.com/microsoft/IoT-For-Beginners/blob/main/1-getting-started/lessons/2-deeper-dive/README.md | MIT | MCU vs SBC, CPU/memory/IO, FreeRTOS/ThreadX/Zephyr, ATmega/RPi |
| 08 | Более глубокое погружение в IoT | ru | microsoft/IoT-For-Beginners (translations/ru, lesson 2) | ~3723 (prose) | https://github.com/microsoft/IoT-For-Beginners/blob/main/translations/ru/1-getting-started/lessons/2-deeper-dive/README.md | MIT | те же; омоним «плата/доска», значения напряжения |
| 09 | Подключение устройства к Интернету | en | microsoft/IoT-For-Beginners (lesson 4) | ~4203 (prose) | https://github.com/microsoft/IoT-For-Beginners/blob/main/1-getting-started/lessons/4-connect-internet/README.md | MIT | MQTT broker/topics/QoS/publish-subscribe, telemetry, JSON payloads |
| 09 | Подключение устройства к Интернету | ru | microsoft/IoT-For-Beginners (translations/ru, lesson 4) | ~3572 (prose) | https://github.com/microsoft/IoT-For-Beginners/blob/main/translations/ru/1-getting-started/lessons/4-connect-internet/README.md | MIT | те же; MQTT-топики латиницей, омоним «значение» |

### Пояснения

**Объём слов (проза):** количество слов вне fenced-блоков (``` ... ```). Для KiCad en полный документ >10 000 слов — учтено после вычленения текста вне кода/картинок.

**no-reference:** статус для пар, для которых русская версия не найдена (или не является официальным переводом английского оригинала). Причина — официальный raw-переведённый документ из источника `reference-en`, `docs-content` или kiCAD отсутствует; обнаруженные копии arduino.ru/iarduino.ru/docs.kicad.org являются рендер-копиями без проверяемого raw-источника.

**Лицензия:** подтверждена через GitHub API (/license endpoint) или официальные страницы проектов.

**Retired:** источник помечен авторами как устаревший и не поддерживаемый (PortManipulation).

**IoT-For-Beginners SHA:** 6ae558ee2b0aaade53f08b0f76505d5ea9736c43 (main, commit message "chore(i18n): sync translations with latest source changes (#579)").

### Статус no-reference

| Pair | Описание |
|---|---|
| 01-kicad-getting-started/ | single-language pair — английский текст скопирован с kicad-doc/raw; официальный русский перевод не найден на raw-эндпоинте |
| 02-arduino-serial/ | single-language pair — reference-en; arduino.ru/Reference/Serial — рендер-копия, забракована |
| 03-adc-conversion/ | single-language pair — reference-en; arduino.ru/Reference/AnalogRead — рендер-копия, забракована |
| 04-timer-interrupts/ | single-language pair — reference-en; arduino.ru/Reference/AttachInterrupt — рендер-копия, забракована |
| 05-register-access/ | single-language pair — docs-content/retired; arduino.ru Tutorial — рендер-копия, забракована |
| 07-debug-proshivka/ | single-language pair — docs-content/learn; lesson.iarduino.ru — рендер-копия, забракована |

Все остальные пары (06, 08, 09) используют официальные переводы сообщества Microsoft IoT-For-Beginners (`translations/ru/...`).

### История замен

| Дата | действие | файл | старый → новый | verdict |
|---|---|---|---|---|
| 2026-11-25 | замена перепечатанных файлов на raw-копии (en) | 01–05, 07 en.md | реплика → kicad-doc/reference-en/docs-content/raw | OK |
| 2026-11-25 | удаление пересказанных файлов ru.md | 01–05, 07 ru.md | arduino.ru/iarduino.ru/render-copy (архив .scratch/rejected_electronics_v2 очищен после приёмки) | удалено |
| 2026-11-25 | добавление новых пар (en+ru) | 06, 08, 09 | microsoft/IoT-For-Beginners/raw | OK побайтово |
| 2026-11-25 | фикс trailing newline в 07/en.md | 07/en.md | +\n → без \n | OK побайтово |
