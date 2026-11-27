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

- id: NM-01 | ожидание: перевод | описание: **Sensor / датчик vs transducer / преобразователь.** Датчик собирает данные из физического мира; в некоторых контекстах используется «сенсор», но канонический термин — датчик.
- id: NM-02 | ожидание: перевод | описание: **Actuator / исполнительный механизм.** Не путать с «привод» (в механике), здесь именно компонент, подающий воздействие на среду.
- id: NM-03 | ожидание: не-перевод | описание: **Pulse-Width Modulation / Широтно-импульсная модуляция (ШИМ).** Стандартный технический термин, не перевести как «модуляцию ширины импульса».
- id: NM-04 | ожидание: не-перевод | описание: **GPIO (General Purpose Input/Output) / GPIO.** Аббревиатура не переводится, но в тексте объясняется.
- id: NM-05 | ожидание: не-перевод | описание: **Pin (контакт вывода):** `A0`, `A1`, `D0`, `D1` — номера контактов Arduino Uno. В русском переводе сохранены латинские обозначения.
- id: NM-06 | ожидание: не-перевод | описание: **Непереводимые идентификаторы:** `analogWrite()`, `digitalWrite()`, `pinMode()` — имена функций Arduino; `B00001000` — битовая константа C++.
- id: NM-07 | ожидание: перевод | описание: **Омоним «вывод»:** pin платы (контакт) vs output (выходной сигнал). Контекст определяет значение.

## Что должен сохранить перевод

```invariants
https://www.seeedstudio.com/blog/2019/10/14/temperature-sensors-for-arduino-projects/
https://developer.microsoft.com/reactor/?WT.mc_id=academic-17441-jabenn
https://youtube.com/playlist?list=PLmsFUfdnGr3xRts0TIwyaHyQuHaNQcb6-
https://black-meadow-040d15503.1.azurestaticapps.net/quiz/5
https://black-meadow-040d15503.1.azurestaticapps.net/quiz/6
https://www.bbc.co.uk/bitesize/guides/zwsbwmn/revision/1
https://wikipedia.org/wiki/Pulse-width_modulation
https://wikipedia.org/wiki/Revolutions_per_minute
https://wikipedia.org/wiki/Light-emitting_diode
https://img.youtube.com/vi/Lqalu1v6aF4/0.jpg
https://img.youtube.com/vi/qR3ekcMlLWA/0.jpg
http://thinglearn.jenlooper.com/curriculum/
https://wikipedia.org/wiki/Potentiometer
https://wikipedia.org/wiki/Up_to_eleven
https://wikipedia.org/wiki/Duty_cycle
https://wikipedia.org/wiki/Thermistor
https://wikipedia.org/wiki/Voltage
https://youtu.be/Lqalu1v6aF4
https://youtu.be/qR3ekcMlLWA
https://github.com/nitya
0000000100101100
analogRead
```
