# NOTES — «Подключите ваше устройство к Интернету» (IoT For Beginners — Урок 4)

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://raw.githubusercontent.com/microsoft/IoT-For-Beginners/6ae558ee2b0aaade53f08b0f76505d5ea9736c43/1-getting-started/lessons/4-connect-internet/README.md> | Microsoft, IoT-For-Beginners, main ветвь (SHA 6ae558e) | MIT (<https://github.com/microsoft/IoT-For-Beginners/blob/main/LICENSE>) | 2026-11-25 |
| ru | <https://raw.githubusercontent.com/microsoft/IoT-For-Beginners/6ae558ee2b0aaade53f08b0f76505d5ea9736c43/translations/ru/1-getting-started/lessons/4-connect-internet/README.md> | Microsoft, IoT-For-Beginners (официальный перевод сообщества) | MIT | 2026-11-25 |

Оба файла — побайтовые копии источников на закреплённой ревизии `6ae558ee2b0aaade53f08b0f76505d5ea9736c43` (проверено `diff`, пусто). Официальный русский перевод существует в репозитории по пути `translations/ru/1-getting-started/lessons/4-connect-internet/README.md`. Способ верификации: raw-побайтово.

## Совпадение пар

**Структурно полное совпадение.** В обоих файлах 25 одноимённых заголовков `#`–`##`–`###`–`####` в одном порядке: Connect your device to the Internet → Подключите ваше устройство к Интернету / Communication protocols → Протоколы связи / Message Queueing Telemetry Transport (MQTT) → Message Queueing Telemetry Transport (MQTT) / Connect your IoT device to MQTT → Подключите ваше IoT-устройство к MQTT / Task → Задание / A deeper dive into MQTT → Более глубокое изучение MQTT / Telemetry → Телеметрия / Send telemetry from your IoT device → Отправка телеметрии с вашего IoT-устройства / Task - send telemetry from your IoT device → Задание — отправка телеметрии с вашего IoT-устройства / Install Python and VS Code → Установите Python и VS Code / Configure a Python virtual environment → Настройка виртуального окружения Python / Write the server code → Написание серверного кода / How often should telemetry be sent? → Как часто следует отправлять телеметрию? / Loss of connectivity → Потеря соединения / Commands → Команды / Send commands to the MQTT broker → Отправка команд на MQTT-брокер / Handle commands on the IoT device → Обработка команд на IoT-устройстве / Loss of connectivity (дубль) → Потеря соединения (дубль) / 🚀 Challenge → 🚀 Задание / Post-lecture quiz → Викторина после лекции / Review & Self Study → Обзор и самостоятельное изучение / Assignment → Задание.

Сравнение структурное (вывод `compare_pair.sh`):
- код-блоки fenced: en=0, ru=0 (код представлен как inline-блоки и описания)
- Идентичные строки: 282 из 276 строк ru дословно совпадают с en
- Заголовки: en=25, ru=25, все попарно сопоставлены

Расхождения:
- Единственный различающийся URL: `https://github.com/Azure/co-op-translator` присутствует только в ru-файле.
- Проза (слова вне fenced-блоков): en~4203 слова, ru~3572 слова. Перевод усечён относительно оригинала: некоторые примеры и объяснения сокращены или опущены.

## Трудные места

1. **MQTT / MQTT.** Название протокола не переводится. Расшифровка: Message Queueing Telemetry Transport → система передачи телеметрических данных через систему очередей.
2. **Broker / брокер.** Серверная сторона MQTT-протокола, принимающая и рассылающая сообщения. Не путать с облачным брокером (AWS IoT Broker, Azure IoT Hub).
3. **Topic / топик.** Канал обмена сообщениями в MQTT. Формат: `/topic/name`. Не переводить имя топики.
4. **Publish / подписаться на тему vs подчиняться:** Publish → Публикация (отправка), Subscribe → Подписка (получение). В русском переведены как «отправка» и «подписка», но термины MQTT — publish/subscribe — имеют специфику.
5. **Payload / полезная нагрузка.** JSON-тело сообщения MQTT.
6. **Retain flag / флаг retain.** MQTT-флаг хранения последнего значения.
7. **QoS (Quality of Service) levels 0/1/2.** Уровень доставки в MQTT. Не переводить: QoS 0, QoS 1, QoS 2.
8. **Telemetry / телеметрия.** Данные, передаваемые дистанционно от датчика/устройства.
9. **Омоним «значение»:** значение телеметрии (numeric telemetry value) vs significance/meaning (значимость параметра).
10. **Омоним «вывод»:** output / вывод команды на пин (digitalWrite pin) vs data output (pub/sub).
11. **Непереводимые идентификаторы:** `mqtt://broker.hivemq.com:1883`, `$SYS/broker/clients/total`, `test/topic`, `/temperature`, `/humidity`, `/led`, `PUB_SUB_MQTT`, `CLIENT_ID` — MQTT-идентификаторы, URI, топики.
12. **Топики MQTT:** `telemetry/arduino/device/sensors`, `/command` — оставить без изменений.

## Что должен сохранить перевод

- Все MQTT-URI: `mqtt://broker.hivemq.com:1883` — точно.
- Все MQTT-топики: `telemetry/arduino/device/sensors`, `/command`, `/temperature`, `/humidity`, `/led`, `$SYS/broker/clients/total` — строго.
- Все имена переменных и констант в коде: `mqtt_username`, `mqtt_password`, `client_id`, `broker`, `port`, `topic`, `message`, `cmd`, `LED_BUILTIN`, `PUB_SUB_MQTT`, `TOPIC_LED`, `CLIENT_ID`, `SUB_TOPIC_LED` — латиницей.
- Код Python: все листинги `client.publish()`, `client.subscribe()`, `callback()` — без изменений.
- Номера портов: `1883`, `8000` — точно.
- Названия инструментов: VS Code, pip, pipenv — не переводить.
- Типы данных JSON: `{"led": "on"}`, `{"led": "off"}` — формат JSON не менять.
- Ссылка на sketchnote: `../../../sketchnotes/lesson-4.jpg`.
- Библейские ссылки: `https://broker.hivemq.com`, `https://www.mosquitto.org` — точные URL.
