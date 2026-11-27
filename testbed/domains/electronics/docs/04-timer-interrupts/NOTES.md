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

- id: NM-01 | ожидание: не-перевод | описание: LOW, CHANGE, RISING, FALLING, HIGH — зарезервированные слова, не переводить. Различие RISING/FALLING критично.
- id: NM-02 | ожидание: не-перевод | описание: `attachInterrupt()`, `detachInterrupt()`, `digitalPinToInterrupt()` — имена функций.
- id: NM-03 | ожидание: не-перевод | описание: `blink()` — имя пользовательской функции ISR. Не переименовывать.
- id: NM-04 | ожидание: не-перевод | описание: `setup()`, `loop()`, `pinMode()`, `digitalWrite()` — базовые функции Ардуино.
- id: NM-05 | ожидание: перевод | описание: `byte` — тип данных C/C++.
- id: NM-06 | ожидание: перевод | описание: `int` — тип данных C/C++.
- id: NM-07 | ожидание: перевод | описание: `volatile` — спецификатор типа.
- id: NM-08 | ожидание: не-перевод | описание: `HIGH`, `LOW` — константы уровня.
- id: NM-09 | ожидание: перевод | описание: Пины 0…21 — точное соответствие обязательно.
- id: NM-10 | ожидание: не-перевод | описание: int.0, int.1, … int.5 — идентификаторы внешних прерываний.
- id: NM-11 | ожидание: не-перевод | описание: Форматы сопоставления: `int.0 = pin 2` (UNO), `int.0 = pin 3` (Leonardo).
- id: NM-12 | ожидание: перевод | описание: **порт** — в русском тексте: «на цифровом порту 2» = pin/контакт, а not communication port (Serial).
- id: NM-13 | ожидание: перевод | описание: **вывод / контакт / пин** — русский смешивает «порт», «пин», «контакт» для обозначения одного и того же concept.
- id: NM-14 | ожидание: перевод | описание: **прерывание** — external interrupt vs таймерное прерывание (timer interrupt). В данном тексте речь только об external interrupts.
- id: NM-15 | ожидание: перевод | описание: «digitalPinToInterrupt» — функция, написана латиницей.
- id: NM-16 | ожидание: перевод | описание: «interrupt service routine» — термин, процитирован кириллицей с латинским словом.

## Что должен сохранить перевод

```invariants
attachInterrupt(digitalPinToInterrupt(pin), ISR, mode)
attachInterrupt(interrupt, ISR, mode)
http://gammon.com.au/interrupts[Nick
attachInterrupt(pin, ISR, mode)
digitalPinToInterrupt(3)
delayMicroseconds()
attachInterrupt()
Ethernet
Leonardo
Mega2560
micros()
millis()
volatile
FALLING
blink()
delay()
setup()
CHANGE
RISING
RP2040
loop()
ESP32
Sense
int.0
int.5
32u4
GIGA
HIGH
Nano
Rev2
WiFi
Zero
byte
328
BLE
Due
IoT
LOW
MKR
UNO
21
```
