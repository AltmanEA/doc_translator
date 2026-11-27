# NOTES — analogRead() — чтение аналогового входа АЦП

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://raw.githubusercontent.com/arduino/reference-en/master/Language/Functions/Analog%20IO/analogRead.adoc> | Arduino LLC, reference-en, ветка `master` | CC BY-SA 3.0 | 2026-11-25 |
| ru | **отсутствует** | — | — | — |

**Статус:** `status: no-reference (en)`. Официального переведённого документа не существует. Ранее существовавший `ru.md` был пересказом страницы arduino.ru/Reference/AnalogRead (рендер-копия без проверяемого raw-источника), забракован и удалён.

## Проверка источника

Файл `en.md` — побайтовая копия raw-источника (check_pair.sh → OK).
Источник: Arduino reference-en, ветка `master`, asciidoc формат.

## Трудные места

- id: NM-01 | ожидание: перевод | описание: Разрешение АЦП: «10 бит» ↔ «10 bits», «12 бит» ↔ «12 bits», «14 bits» (только EN), «16 bits» (только EN). Кириллический «бит» не должен меняться на латинское «bit».
- id: NM-02 | ожидание: перевод | описание: Напряжение: «5 Volts» ↔ «5 Вольт», «3.3 Volts» ↔ «3.3 Вольта».
- id: NM-03 | ожидание: не-перевод | описание: A0…A14 — номера аналоговых входов. Не переводить.
- id: NM-04 | ожидание: перевод | описание: Форматы указания диапазонов: «A0 to A5» (EN).
- id: NM-05 | ожидание: перевод | описание: АЦП (аналого-цифровой преобразователь) — впервые упоминается с расшифровкой, далее только аббревиатура.
- id: NM-06 | ожидание: не-перевод | описание: Uno, Mega, Nano, Micro, Leonardo, Zero, Due, MKR, GIGA, RP2040, ESP32, IoT, BLE — марки плат, не переводить.
- id: NM-07 | ожидание: перевод | описание: ATmega — архитектура микроконтроллера.
- id: NM-08 | ожидание: перевод | описание: **вывод** — pin платы (контакт) vs вывод данных (Serial output). В тексте: «выход» = usable pins, «вывод» = physical contact.
- id: NM-09 | ожидание: перевод | описание: **порт** — в русском тексте «номер порта аналогового входа» — здесь порт = pin, а не communication port.
- id: NM-10 | ожидание: перевод | описание: **разрешение** — resolution АЦП, не document permissions.
- id: NM-11 | ожидание: перевод | описание: «10,000 раз в секунду» (RU) vs «10,000 times a second» (EN) — английская запятая как группировщик.
- id: NM-12 | ожидание: перевод | описание: «0.0049» — десятичная дробь.
- id: NM-13 | ожидание: не-перевод | описание: `analogRead()`, `analogReference()`, `analogReadResolution()` — имена функций.
- id: NM-14 | ожидание: перевод | описание: `int` — тип данных C/C++.
- id: NM-15 | ожидание: не-перевод | описание: `setup()`, `loop()` — функции Ардуино.
- id: NM-16 | ожидание: не-перевод | описание: `Serial.begin()`, `Serial.println()` — методы Serial.

## Что должен сохранить перевод

```invariants
http://arduino.cc/en/Tutorial/AnalogInputPins[Description
analogReadResolution()
analogReference()
analogRead(pin)
analogRead()
analogPin
Leonardo
Micro
setup
GIGA
Mega
Nano
Zero
loop
A14
Due
MKR
int
val
A0
```
