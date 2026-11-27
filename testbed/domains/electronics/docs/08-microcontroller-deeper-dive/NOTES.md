# NOTES — «Более глубокое погружение в IoT» (IoT For Beginners — Урок 2)

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://raw.githubusercontent.com/microsoft/IoT-For-Beginners/6ae558ee2b0aaade53f08b0f76505d5ea9736c43/1-getting-started/lessons/2-deeper-dive/README.md> | Microsoft, IoT-For-Beginners, main ветвь (SHA 6ae558e) | MIT (<https://github.com/microsoft/IoT-For-Beginners/blob/main/LICENSE>) | 2026-11-25 |
| ru | <https://raw.githubusercontent.com/microsoft/IoT-For-Beginners/6ae558ee2b0aaade53f08b0f76505d5ea9736c43/translations/ru/1-getting-started/lessons/2-deeper-dive/README.md> | Microsoft, IoT-For-Beginners (официальный перевод сообщества) | MIT | 2026-11-25 |

Оба файла — побайтовые копии источников на закреплённой ревизии `6ae558ee2b0aaade53f08b0f76505d5ea9736c43` (проверено `diff`, пусто). Официальный русский перевод существует в репозитории по пути `translations/ru/1-getting-started/lessons/2-deeper-dive/README.md`. Способ верификации: raw-побайтово.

## Совпадение пар

**Структурно полное совпадение.** В обоих файлах 26 одноимённых заголовков `#`–`##`–`###`–`####` в одном порядке: A deeper dive into IoT → Более глубокое погружение в IoT / Components of an IoT application → Компоненты IoT-приложения (The Thing → Вещь / The Internet → Интернет / IoT on the Edge → IoT на границе / IoT Security → Безопасность IoT) / Deeper dive into microcontrollers → Более глубокое погружение в микроконтроллеры (CPU → CPU / Task → Задание / Memory → Память / Input/Output → Ввод/Вывод / Task → Задание / Physical size → Физический размер / Frameworks and operating systems → Фреймворки и операционные системы / Arduino → Arduino) / Deeper dive into single-board computers → Более глубокое погружение в одноплатные компьютеры (Raspberry Pi → Raspberry Pi / Task → Задание / Programming single-board computers → Программирование одноплатных компьютеров / Use of single-board computers in professional IoT deployments → Использование одноплатных компьютеров в профессиональных IoT-разработках) / 🚀 Challenge → 🚀 Задание / Post-lecture quiz → Викторина перед лекцией / Review & Self Study → Обзор и самостоятельное изучение / Assignment → Задание.

Сравнение структурное (вывод `compare_pair.sh`):
- код-блоки fenced: en=0, ru=0 (код представлен как описания, а не блок-листинги)
- Идентичные строки: 132 из 142 строк ru дословно совпадают с en
- Заголовки: en=26, ru=26, все попарно сопоставлены

Расхождения:
- Единственный различающийся URL: `https://github.com/Azure/co-op-translator` присутствует только в ru-файле.
- В русском языке текст в среднем длиннее en (~50 817 байт vs ~27 371 байт), что типично для машинного перевода (расширение ~85%). Проза (слова вне кода) — en~4328 слов, ru~3723 слова (ru меньше, так как больше таблиц и списков без прозы).

## Трудные места

- id: NM-01 | ожидание: перевод | описание: **Microcontroller / микроконтроллер (MCU).** Не путать с microprocessor / микропроцессор. MCU включает RAM, ROM, GPIO — чип, готовый к выполнению задач.
- id: NM-02 | ожидание: перевод | описание: **Single-board computer / одноплатный компьютер (SBC).** Raspberry Pi — классический пример. Свой процессор, RAM, ОС.
- id: NM-03 | ожидание: не-перевод | описание: **CPU / центральный процессор.** Термин обычно не переводится, в тексте встречается латиницей.
- id: NM-04 | ожидание: перевод | описание: **Memory / память.** В контексте MCU: SRAM, flash memory, EEPROM. Не путать оперативную и энергонезависимую память.
- id: NM-05 | ожидание: перевод | описание: **Input/Output / ввод-вывод.** В контексте пинов: input pin (вход), output pin (выход).
- id: NM-06 | ожидание: перевод | описание: **Pin vs lead:** вывод микросхемы (pin) vs вывод компонента (lead). В данном тексте — pin контакта платы.
- id: NM-07 | ожидание: перевод | описание: **Board / плата.** В английском часто используется для обозначения физической платы (Arduino board). В русском аналог «плата» может конфликтовать с доской; контекст определяет значение.
- id: NM-08 | ожидание: перевод | описание: **Омоним «значение»:** numeric value (числовое значение переменной) vs significance/value (значимость параметра).
- id: NM-09 | ожидание: не-перевод | описание: **Непереводимые идентификаторы:** ATmega328p, ATmega2560, RP2040, STM32, Arduino Uno, Arduino Mega, Raspberry Pi, Arduino IDE — марки и имена продуктов.
- id: NM-10 | ожидание: не-перевод | описание: **Пины:** D2–D13, A0–A5, TX, RX, GND, 5V, 3.3V — контакты плат, не переводить.
- id: NM-11 | ожидание: перевод | описание: **Фреймворки и ОС:** Arduino Framework, FreeRTOS, ThreadX, Zephyr RTOS — названия фреймворков и ОС.

## Что должен сохранить перевод

```invariants
https://www.npr.org/sections/thetwo-way/2018/06/05/617196788/s-c-mom-says-baby-monitor-was-hacked-experts-say-many-devices-are-vulnerable
https://www.arduino.cc/reference/en/language/functions/digital-io/digitalread/
https://www.raspberrypi.org/documentation/hardware/raspberrypi/gpio/README.md
https://www.eejournal.com/article/what-the-faq-are-cpus-mpus-mcus-and-gpus/
https://azure.microsoft.com/services/rtos/?WT.mc_id=academic-17441-jabenn
https://developer.microsoft.com/reactor/?WT.mc_id=academic-17441-jabenn
https://youtube.com/playlist?list=PLmsFUfdnGr3xRts0TIwyaHyQuHaNQcb6-
https://www.arduino.cc/reference/en/language/functions/time/delay/
https://www.edn.com/tiny-arm-cortex-m0-based-mcu-shrinks-package/
https://www.raspberrypi.org/blog/raspberry-pi-compute-module-4/
https://www.raspberrypi.org/documentation/usage/gpio/README.md
https://www.raspberrypi.org/products/raspberry-pi-4-model-b/
https://black-meadow-040d15503.1.azurestaticapps.net/quiz/3
https://black-meadow-040d15503.1.azurestaticapps.net/quiz/4
https://www.seeedstudio.com/Wio-Terminal-p-4509.html
https://wikipedia.org/wiki/Central_processing_unit
https://wikipedia.org/wiki/Air_gap_(networking
https://img.youtube.com/vi/t0SySWw3z9M/0.jpg
https://img.youtube.com/vi/tTZYf9EST1E/0.jpg
https://wikipedia.org/wiki/Instruction_cycle
https://www.arduino.cc/en/Guide/Introduction
https://wikipedia.org/wiki/Event_loop
https://wikipedia.org/wiki/Stuxnet
https://wikipedia.org/wiki/Hertz
https://www.zephyrproject.org
https://youtu.be/t0SySWw3z9M
https://youtu.be/tTZYf9EST1E
https://github.com/nitya
https://www.freertos.org
Raspberry Pi Zero
digitalRead
FreeRTOS
Zephyr
HIGH
LOW
```
