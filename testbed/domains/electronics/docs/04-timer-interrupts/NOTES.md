# NOTES — attachInterrupt() — внешние прерывания

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://raw.githubusercontent.com/arduino/reference-en/master/Language/Functions/External%20Interrupts/attachInterrupt.adoc> | Arduino LLC, reference-en, ветка `master` | CC BY-SA 3.0 | 2026-11-25 |
| ru | **отсутствует** | — | — | — |

**Статус:** `status: no-reference (en)`. Официального переведённого документа не существует. Ранее существовавший `ru.md` был пересказом страницы arduino.ru/Reference/AttachInterrupt (рендер-копия без проверяемого raw-источника), забракован и удалён.

## Проверка источника

Файл `en.md` — побайтовая копия raw-источника (check_pair.sh → OK).
Источник: Arduino reference-en, ветка `master`, asciidoc формат.

## Трудные места

**Именованные константы режимов:**
- LOW, CHANGE, RISING, FALLING, HIGH — зарезервированные слова, не переводить. Различие RISING/FALLING критично.

**Имена функций:**
- `attachInterrupt()`, `detachInterrupt()`, `digitalPinToInterrupt()` — имена функций.
- `blink()` — имя пользовательской функции ISR. Не переименовывать.
- `setup()`, `loop()`, `pinMode()`, `digitalWrite()` — базовые функции Ардуино.

**Однобайтовые регистры/типы:**
- `byte` — тип данных C/C++.
- `int` — тип данных C/C++.
- `volatile` — спецификатор типа.
- `HIGH`, `LOW` — константы уровня.

**Номера контактов и прерываний:**
- Пины 0…21 — точное соответствие обязательно.
- int.0, int.1, … int.5 — идентификаторы внешних прерываний.
- Форматы сопоставления: `int.0 = pin 2` (UNO), `int.0 = pin 3` (Leonardo).

**Омонимы:**
- **порт** — в русском тексте: «на цифровом порту 2» = pin/контакт, а not communication port (Serial).
- **вывод / контакт / пин** — русский смешивает «порт», «пин», «контакт» для обозначения одного и того же concept.
- **прерывание** — external interrupt vs таймерное прерывание (timer interrupt). В данном тексте речь только об external interrupts.

**Слова из английского в русском тексте:**
- «digitalPinToInterrupt» — функция, написана латиницей.
- «interrupt service routine» — термин, процитирован кириллицей с латинским словом.

## Что должен сохранить перевод

1. Все имена функций: `attachInterrupt()`, `detachInterrupt()`, `digitalPinToInterrupt()`, `blink()`, `setup()`, `loop()`, `pinMode()`, `digitalWrite()`.
2. Константы режимов: `LOW`, `CHANGE`, `RISING`, `FALLING`, `HIGH` — строго латиницей.
3. Типы данных C/C++: `int`, `byte`, `volatile`.
4. Номера пинов и прерываний (`0`–`21`, `int.0`–`int.5`).
5. Названия плат: `UNO`, `Mega`, `Mega2560`, `Leonardo`, `Due`, `Ethernet`, `Nano`, `Zero`, `MKR`, `GIGA`, `RP2040`, `ESP32`, `IoT`, `BLE`, `328`, `32u4`, `WiFi`, `Rev2`, `Sense`.
6. Идентификаторы из таблицы плат точно.
