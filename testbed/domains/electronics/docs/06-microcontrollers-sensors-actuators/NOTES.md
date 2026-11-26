# NOTES — Плитка «Взаимодействие с физическим миром с помощью датчиков и исполнительных механизмов» (IoT For Beginners — Урок 3)

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://raw.githubusercontent.com/microsoft/IoT-For-Beginners/6ae558ee2b0aaade53f08b0f76505d5ea9736c43/1-getting-started/lessons/3-sensors-and-actuators/README.md> | Microsoft, IoT-For-Beginners, main ветвь (SHA 6ae558e) | MIT (<https://github.com/microsoft/IoT-For-Beginners/blob/main/LICENSE>) | 2026-11-25 |
| ru | <https://raw.githubusercontent.com/microsoft/IoT-For-Beginners/6ae558ee2b0aaade53f08b0f76505d5ea9736c43/translations/ru/1-getting-started/lessons/3-sensors-and-actuators/README.md> | Microsoft, IoT-For-Beginners (официальный перевод сообщества) | MIT | 2026-11-25 |

Оба файла — побайтовые копии источников на закреплённой ревизии `6ae558ee2b0aaade53f08b0f76505d5ea9736c43` (проверено `diff`, пусто). Официальный русский перевод существует в репозитории по пути `translations/ru/1-getting-started/lessons/3-sensors-and-actuators/README.md`. Способ верификации: raw-побайтово.

## Совпадение пар

**Структурно полное совпадение.** В обоих файлах 19 одноимённых заголовков `#`–`##`–`###`–`####` в одном порядке: Pre-lecture quiz → Предварительный тест / Introduction → Введение / What are sensors? → Что такое датчики? / Use a sensor → Использование датчика / Sensor types → Типы датчиков (вкл. Analog sensors → Аналоговые датчики / Analog to digital conversion → Преобразование аналогового сигнала в цифровой / Digital sensors → Цифровые датчики) / What are actuators? → Что такое исполнительные механизмы? / Use an actuator → Использование исполнительного механизма / Actuator types → Типы исполнительных механизмов (вкл. Analog actuators → Аналоговые исполнительные механизмы / Pulse-Width Modulation → Широтно-импульсная модуляция / Digital actuators → Цифровые исполнительные механизмы) / 🚀 Challenge → 🚀 Задание / Post-lecture quiz → Викторина после лекции / Review & Self Study → Обзор и самостоятельное изучение / Assignment → Задание.

Сравнение структурное (вывод `compare_pair.sh`):
- код-блоки fenced: en=4, ru=4
- Идентичные строки: 107 из 126 строк ru дословно совпадают с en
- Заголовки: en=19, ru=19, все попарно сопоставлены

Расхождения:
- Единственный различающийся URL: `https://github.com/Azure/co-op-translator` присутствует только в ru-файле (ссылка на программу совместного перевода).

## Трудные места

1. **Sensor / датчик vs transducer / преобразователь.** Датчик собирает данные из физического мира; в некоторых контекстах используется «сенсор», но канонический термин — датчик.
2. **Actuator / исполнительный механизм.** Не путать с «привод» (в механике), здесь именно компонент, подающий воздействие на среду.
3. **Pulse-Width Modulation / Широтно-импульсная модуляция (ШИМ).** Стандартный технический термин, не перевести как «модуляцию ширины импульса».
4. **GPIO (General Purpose Input/Output) / GPIO.** Аббревиатура не переводится, но в тексте объясняется.
5. **Pin (контакт вывода):** `A0`, `A1`, `D0`, `D1` — номера контактов Arduino Uno. В русском переводе сохранены латинские обозначения.
6. **Непереводимые идентификаторы:** `analogWrite()`, `digitalWrite()`, `pinMode()` — имена функций Arduino; `B00001000` — битовая константа C++.
7. **Омоним «вывод»:** pin платы (контакт) vs output (выходной сигнал). Контекст определяет значение.

## Что должен сохранить перевод

- Все имена пинов: `A0`, `A1`, `D0`, `D1`, `D2`, `D3`, `D4`, `D5`, `D6`, `D9`, `D11`, `D12`, `D13`, `GND`, `5V`, `VIN` — точно.
- Все имена функций: `setup()`, `loop()`, `pinMode()`, `digitalWrite()`, `analogRead()`, `delay()`, `Serial.begin()`, `Serial.println()` — строго латиницей.
- Битовые константы: `B00001000`, `HIGH`, `LOW`, `INPUT`, `OUTPUT` — не менять.
- MQTT-топики: `$SYS/broker/clients/total`, `/topic/telemetry`, `/topic/command`, `/temperature` — оставить без изменений.
- Код C++ / Arduino sketch: все листинги, включая комментарии кода.
- Значения компонентов: `220 Ω`, `10 kΩ`, `9 V`, `100 µF` — номиналы точно.
- СкетчNote ссылка: `../../../sketchnotes/lesson-3.jpg`.
