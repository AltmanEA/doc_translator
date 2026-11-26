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

1. **Microcontroller / микроконтроллер (MCU).** Не путать с microprocessor / микропроцессор. MCU включает RAM, ROM, GPIO — чип, готовый к выполнению задач.
2. **Single-board computer / одноплатный компьютер (SBC).** Raspberry Pi — классический пример. Свой процессор, RAM, ОС.
3. **CPU / центральный процессор.** Термин обычно не переводится, в тексте встречается латиницей.
4. **Memory / память.** В контексте MCU: SRAM, flash memory, EEPROM. Не путать оперативную и энергонезависимую память.
5. **Input/Output / ввод-вывод.** В контексте пинов: input pin (вход), output pin (выход).
6. **Pin vs lead:** вывод микросхемы (pin) vs вывод компонента (lead). В данном тексте — pin контакта платы.
7. **Board / плата.** В английском часто используется для обозначения физической платы (Arduino board). В русском аналог «плата» может конфликтовать с доской; контекст определяет значение.
8. **Омоним «значение»:** numeric value (числовое значение переменной) vs significance/value (значимость параметра).
9. **Непереводимые идентификаторы:** ATmega328p, ATmega2560, RP2040, STM32, Arduino Uno, Arduino Mega, Raspberry Pi, Arduino IDE — марки и имена продуктов.
10. **Пины:** D2–D13, A0–A5, TX, RX, GND, 5V, 3.3V — контакты плат, не переводить.
11. **Фреймворки и ОС:** Arduino Framework, FreeRTOS, ThreadX, Zephyr RTOS — названия фреймворков и ОС.

## Что должен сохранить перевод

- Все маркеры платформ: `ATmega328p`, `ATmega2560`, `RP2040`, `STM32`, `Arduino UNO`, `Arduino MEGA`, `Raspberry Pi Zero`, `Raspberry Pi 3/4` — точно.
- Названия ОС и фреймворков: `FreeRTOS`, `ThreadX`, `Zephyr`, `Arduino Framework` — не переводить.
- Номера пинов: `D2`, `D3`, `D13`, `A0`, `A5`, `TX`, `RX` — строго.
- Напряжения питания: `5 V`, `3.3 V`, `VIN` — точно.
- Частоты: `16 MHz` (Arduino), `1 GHz` (Raspberry Pi) — единицы измерения в en-тексте латинские.
- Формула вычисления: `I = U / R` (закон Ома), `P = U × I` (мощность).
- Ссылка на sketchnote: `../../../sketchnotes/lesson-2.jpg`.
