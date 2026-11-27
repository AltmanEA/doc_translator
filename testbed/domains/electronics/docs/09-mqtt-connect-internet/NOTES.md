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

- id: NM-01 | ожидание: не-перевод | описание: **MQTT / MQTT.** Название протокола не переводится. Расшифровка: Message Queueing Telemetry Transport → система передачи телеметрических данных через систему очередей.
- id: NM-02 | ожидание: перевод | описание: **Broker / брокер.** Серверная сторона MQTT-протокола, принимающая и рассылающая сообщения. Не путать с облачным брокером (AWS IoT Broker, Azure IoT Hub).
- id: NM-03 | ожидание: не-перевод | описание: **Topic / топик.** Канал обмена сообщениями в MQTT. Формат: `/topic/name`. Не переводить имя топики.
- id: NM-04 | ожидание: перевод | описание: **Publish / подписаться на тему vs подчиняться:** Publish → Публикация (отправка), Subscribe → Подписка (получение). В русском переведены как «отправка» и «подписка», но термины MQTT — publish/subscribe — имеют специфику.
- id: NM-05 | ожидание: перевод | описание: **Payload / полезная нагрузка.** JSON-тело сообщения MQTT.
- id: NM-06 | ожидание: перевод | описание: **Retain flag / флаг retain.** MQTT-флаг хранения последнего значения.
- id: NM-07 | ожидание: не-перевод | описание: **QoS (Quality of Service) levels 0/1/2.** Уровень доставки в MQTT. Не переводить: QoS 0, QoS 1, QoS 2.
- id: NM-08 | ожидание: перевод | описание: **Telemetry / телеметрия.** Данные, передаваемые дистанционно от датчика/устройства.
- id: NM-09 | ожидание: перевод | описание: **Омоним «значение»:** значение телеметрии (numeric telemetry value) vs significance/meaning (значимость параметра).
- id: NM-10 | ожидание: перевод | описание: **Омоним «вывод»:** output / вывод команды на пин (digitalWrite pin) vs data output (pub/sub).
- id: NM-11 | ожидание: не-перевод | описание: **Непереводимые идентификаторы:** `mqtt://broker.hivemq.com:1883`, `$SYS/broker/clients/total`, `test/topic`, `/temperature`, `/humidity`, `/led`, `PUB_SUB_MQTT`, `CLIENT_ID` — MQTT-идентификаторы, URI, топики.
- id: NM-12 | ожидание: не-перевод | описание: **Топики MQTT:** `telemetry/arduino/device/sensors`, `/command` — оставить без изменений.

## Что должен сохранить перевод

```invariants
python
    import json
    import time

    import paho.mqtt.client as mqtt

    id = '<ID>'

    client_telemetry_topic = id + '/telemetry'
    client_name = id + 'nightlight_server'

    mqtt_client = mqtt.Client(client_name)
    mqtt_client.connect('test.mosquitto.org')

    mqtt_client.loop_start()

    def handle_telemetry(client, userdata, message):
        payload = json.loads(message.payload.decode())
        print("Message received:", payload)

    mqtt_client.subscribe(client_telemetry_topic)
    mqtt_client.on_message = handle_telemetry

    while True:
        time.sleep(2)
output
    (.venv) ➜  nightlight-server python app.py
    Message received: {'light': 0}
    Sending message: {'led_on': True}
    Message received: {'light': 400}
    Sending message: {'led_on': False}
python
    command = { 'led_on' : payload['light'] < 300 }
    print("Sending message:", command)

    client.publish(server_command_topic, json.dumps(command))
output
    (.venv) ➜  nightlight-server python app.py
    Message received: {'light': 0}
    Message received: {'light': 400}
https://marketplace.visualstudio.com/items?WT.mc_id=academic-17441-jabenn&itemName=ms-python.vscode-pylance
output
    ➜  nightlight-server source .venv/bin/activate
    (.venv) ➜  nightlight
output
    (.venv) ➜  nightlight-server python --version
    Python 3.9.1
https://developer.microsoft.com/reactor/?WT.mc_id=academic-17441-jabenn
https://youtube.com/playlist?list=PLmsFUfdnGr3xRts0TIwyaHyQuHaNQcb6-
https://twitter.com/internetofshit/status/1315736960082808832
https://code.visualstudio.com?WT.mc_id=academic-17441-jabenn
https://black-meadow-040d15503.1.azurestaticapps.net/quiz/7
https://black-meadow-040d15503.1.azurestaticapps.net/quiz/8
sh
    mkdir nightlight-server
    cd nightlight-server
https://www.mosquitto.org/man/mosquitto-conf-5.html
powershell
            .\.venv\Scripts\Activate.ps1
sh
> listener 1883 0.0.0.0
> allow_anonymous true
>
python
    server_command_topic = id + '/commands'
https://wikipedia.org/wiki/Bluetooth_Low_Energy
https://img.youtube.com/vi/O4dd172mZhs/0.jpg
https://img.youtube.com/vi/j-cVCzRDE2Q/0.jpg
https://docs.python.org/3/library/venv.html
cmd
            .venv\Scripts\activate.bat
cmd
        source ./.venv/bin/activate
https://pypi.org/project/paho-mqtt/
https://www.python.org/downloads/
https://wikipedia.org/wiki/MQTT
cmd
        type nul > app.py
https://youtu.be/O4dd172mZhs
https://youtu.be/j-cVCzRDE2Q
sh
    pip install paho-mqtt
sh
    python3 -m venv .venv
https://test.mosquitto.org
cmd
        touch app.py
https://github.com/nitya
sh
    python --version
/telemetry/temperature
livingroom_temperature
thermostat_temperature
https://mosquitto.org
https://www.json.org/
sh
    python app.py
/telemetry/humidity
bedroom_temperature
http://mqtt.org
sh
    code .
/telemetry/*
CTRL+
```
