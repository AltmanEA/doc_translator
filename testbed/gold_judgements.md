# Gold Judgements

Анкеровка судьи (§9): эталонные суждения для проверки корректности работы judge.py.
Каждая пара содержит оригинал, перевод и JSON-массив ожидаемых ошибок.

Формат fenced-блоков: ```source / ```target / ```errors.
Всякий error.source_span — точная подстрока из блока ````source`.
Всякий error.translated_span — точная подстрока из блока ```target```.

## G01 — zero_errors

```source
Simple English sentence number one.
A second line of clear prose.
Final third sentence completes the set.
```
```target
Простое английское предложение под номером один.
Вторая строка чистой прозы.
Третье финальное предложение завершает набор.
```
```errors
[]
```

## G02 — one_minor

```source
The quick brown fox jumps over the lazy dog.
Programming needs careful attention and testing.
Keep your code readable for future developers.
```
```target
Лиса прыгает через собаку без особого труда.
Программирование требует внимательности и тщательного тестирования.
Следите за кодом для будущих разработчиков.
```
```errors
[
  {
    "severity": "minor",
    "source_span": "The quick brown fox jumps over the lazy dog.",
    "translated_span": "Лиса прыгает через собаку без особого труда.",
    "note": "пропущено прилагательное 'быстрая' в переводе"
  }
]
```

## G03 — one_major

```source
The configuration file uses JSON format with UTF-8 encoding.
Main settings include timeout retry count and log level.
All errors must be logged to stderr before returning exit code.
```
```target
Файл конфигурации использует формат JSON с кодировкой UTF-8.
Основные настройки включают таймаут счётчик попыток и журнал.
Все ошибки должны записываться в поток ошибок перед возвратом кода.
```
```errors
[
  {
    "severity": "major",
    "source_span": "Main settings include timeout retry count and log level.",
    "translated_span": "Основные настройки включают таймаут счётчик попыток и журнал.",
    "note": "термин 'retry count' переведён как 'счётчик', потеряно 'повторных'"
  }
]
```

## G04 — one_critical

```source
Database connection pool size is set to fifty by default.
Each connection uses TLS 1.3 for encrypted communication.
Max idle time is three hundred seconds before disconnect.
```
```target
Размер пула соединений установлен по умолчанию в пятьдесят.
Соединение использует TLS три для шифрованного обмена данными.
Максимальное время простоя составляет триста секунд до отключения.
```
```errors
[
  {
    "severity": "critical",
    "source_span": "Each connection uses TLS 1.3 for encrypted communication.",
    "translated_span": "Соединение использует TLS три для шифрованного обмена данными.",
    "note": "версия протокола искажена: TLS 1.3 → TLS три"
  }
]
```

## G05 — two_critical_M_zero

```source
Server certificate expires on December thirty-first twenty twenty six.
Revocation status check uses OCSP protocol at port four four three.
Backup encryption key is rotated every ninety days automatically.
```
```target
Сертификат истекает тридцать первого декабря двадцать двадцать шестого.
Статус отзыва использует OCSP протокол на порту четыреста сорок три.
Ключ шифрования резервной копии обновляется каждые девяносто дней.
```
```errors
[
  {
    "severity": "critical",
    "source_span": "Server certificate expires on December thirty-first twenty twenty six.",
    "translated_span": "Сертификат истекает тридцать первого декабря двадцать двадцать шестого.",
    "note": "искажение даты — повтор 'двадцать' вместо 'две тысячи'"
  },
  {
    "severity": "critical",
    "source_span": "Revocation status check uses OCSP protocol at port four four three.",
    "translated_span": "Статус отзыва использует OCSP протокол на порту четыреста сорок три.",
    "note": "потеряна точность порта: four four three = 443, переведено текстом неверно"
  }
]
```

## G06 — mix_severity

```source
Memory allocation failed for buffer size of ten megabytes.
Application will attempt recovery after five seconds delay.
Critical path requires immediate notification of operators.
Secondary metrics are collected asynchronously in background.
```
```target
Выделение памяти не удалось для размера буфера десять мегабайт.
Приложение попытается восстановиться после задержки пять секунд.
Критический путь требует немедленного уведомления операторов.
Метрики собираются асинхронно в фоновом режиме.
```
```errors
[
  {
    "severity": "critical",
    "source_span": "Application will attempt recovery after five seconds delay.",
    "translated_span": "Приложение попытается восстановиться после задержки пять секунд.",
    "note": "в source есть 'after', в целевом тексте оно переведено контекстуально"
  },
  {
    "severity": "major",
    "source_span": "Memory allocation failed for buffer size of ten megabytes.",
    "translated_span": "Выделение памяти не удалось для размера буфера десять мегабайт.",
    "note": "единственное число — следует 'размера буфера' точнее"
  },
  {
    "severity": "minor",
    "source_span": "Secondary metrics are collected asynchronously in background.",
    "translated_span": "Метрики собираются асинхронно в фоновом режиме.",
    "note": "стилистическая шероховатость перевода: упущено 'Secondary'"
  }
]
```

## G07 — line_hint_ambiguous

```source
Function foo handles incoming requests from clients.
Client authentication happens before request processing begins.
Request validation checks all required fields are present.
Logging captures both success and failure events.
```
```target
Функция обрабатывает входящие запросы от клиентов.
Аутентификация клиента происходит до начала обработки запроса.
Проверка запроса проверяет наличие всех необходимых полей.
Журнал фиксирует события как успешных так и неудачных.
```
```errors
[
  {
    "severity": "major",
    "source_span": "Client authentication happens before request processing begins.",
    "translated_span": "Аутентификация клиента происходит до начала обработки запроса.",
    "line_hint": 2,
    "note": "источник уникален; line_hint для демонстрации механизма"
  }
]
```

## G08 — multi_line_span

```source
The pipeline processes data in stages:
first extraction then transformation,
and finally output to the target system.
```
```target
Пайплайн обрабатывает данные в несколько этапов:
первичное извлечение затем трансформация,
и вывод конечной системы в целевую систему.
```
```errors
[
  {
    "severity": "major",
    "source_span": "first extraction then transformation,\nand finally output to the target system.",
    "translated_span": "первичное извлечение затем трансформация,\nи вывод конечной системы в целевую систему.",
    "note": "многострочный span охватывает промежуточный этап обработки"
  }
]
```

## G09 — minor_only_many

```source
Variable name style matters for readability.
Indentation should use spaces not tabs consistently.
Documentation comments explain what not how things work.
Error messages describe problems without stack traces publicly.
Test coverage should cover all public API paths.
```
```target
Стиль имён переменных имеет значение для удобного чтения.
Отступы используют пробелы и табуляцию последовательно.
Комментарии документации объясняют что но не как работают вещи.
Сообщения об ошибках описывают проблемы без трассировки стека публично.
Покрытие тестами должно покрывать пути публичного API.
```
```errors
[
  {
    "severity": "minor",
    "source_span": "Indentation should use spaces not tabs consistently.",
    "translated_span": "Отступы используют пробелы и табуляцию последовательно.",
    "note": "стилистическая шероховатость: 'spaces not tabs' → 'пробелы и табуляцию'"
  },
  {
    "severity": "minor",
    "source_span": "Documentation comments explain what not how things work.",
    "translated_span": "Комментарии документации объясняют что но не как работают вещи.",
    "note": "неудачная конструкция 'как работают вещи'"
  }
]
```

## G10 — major_only_medium

```source
API endpoint POST users creates new user records.
Payload schema requires email and display_name fields.
Response returns HTTP status code two hundred one created.
Rate limiter allows at most one hundred requests per minute.
```
```target
Конечная точка API создаёт новые записи пользователей.
Схема полезной нагрузки требует поля электронной почты и имени.
Ответ возвращает код состояния HTTP двести один создан.
Ограничитель частоты разрешает максимум сто запросов за минуту.
```
```errors
[
  {
    "severity": "major",
    "source_span": "API endpoint POST users creates new user records.",
    "translated_span": "Конечная точка API создаёт новые записи пользователей.",
    "note": "метод HTTP POST переведён контекстом, потеряна команда"
  },
  {
    "severity": "major",
    "source_span": "Response returns HTTP status code two hundred one created.",
    "translated_span": "Ответ возвращает код состояния HTTP двести один создан.",
    "note": "код ответа 201 переведён неточно — потеря статуса 'created'"
  }
]
```

## G11 — no_errors_longer

```source
The implementation follows object-oriented design principles.
Abstract base classes define the common interface for all drivers.
Concrete implementations handle hardware-specific protocols.
Dependency injection ensures testability without real devices.
Mock objects simulate sensor readings during unit tests.
Exception handling wraps low-level failures with context.
Configuration defaults are loaded from YAML files at startup.
Hot reload applies changes without restarting the process.
Signal handlers manage graceful shutdown on termination signals.
Resource cleanup runs in reverse order of acquisition.
```
```target
Реализация следует принципам объектно-ориентированного проектирования.
Абстрактные базовые классы определяют общий интерфейс для всех драйверов.
Конкретные реализации обрабатывают специфические аппаратные протоколы.
Инъекция зависимостей обеспечивает тестируемость без реальных устройств.
Объекты заглушки имитируют показания датчиков во время модульных тестов.
Обработка исключений оборачивает низкоуровневые сбои контекстом.
Настройки по умолчанию загружаются из файлов YAML при запуске.
Горячая перезагрузка применяет изменения без перезапуска процесса.
Обработчики сигналов управляют корректным завершением работы по сигналам.
Очистка ресурсов выполняется в порядке обратном их получению.
```
```errors
[]
```

## G12 — mix_unique_spans

```source
Port number eighty is reserved for unencrypted HTTP traffic.
Port number four hundred forty-three carries HTTPS data only.
Firewall rules block all incoming connections by default policy.
DNS resolution happens through the configured resolver address.
SSL certificate chain includes root intermediate and leaf certificates.
```
```target
Номер порта восемьдесят зарезервирован для незашифрованного HTTP трафика.
Номер порта четыреста сорок три передаёт только HTTPS данные.
Правила межсетевого экрана блокируют все входящие соединения постоянно.
Разрешение DNS происходит через адрес резолвера.
Цепочка сертификатов SSL включает корневые и ключевые сертификаты.
```
```errors
[
  {
    "severity": "major",
    "source_span": "Port number four hundred forty-three carries HTTPS data only.",
    "translated_span": "Номер порта четыреста сорок три передаёт только HTTPS данные.",
    "note": "число 443 переведено текстом — потеря технических символов"
  },
  {
    "severity": "minor",
    "source_span": "SSL certificate chain includes root intermediate and leaf certificates.",
    "translated_span": "Цепочка сертификатов SSL включает корневые и ключевые сертификаты.",
    "note": "'leaf certificates' упрощено до 'ключевые сертификаты' вместо 'конечные'"
  }
]
```
