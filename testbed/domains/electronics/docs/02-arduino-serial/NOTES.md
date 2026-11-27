# NOTES — Serial — последовательная связь Arduino

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://raw.githubusercontent.com/arduino/reference-en/master/Language/Functions/Communication/Serial.adoc> | Arduino LLC, reference-en, ветка `master` | CC BY-SA 3.0 | 2026-11-25 |
| ru | **отсутствует** | — | — | — |

**Статус:** `status: no-reference (en)`. Официального переведённого документа не существует. Ранее существовавший `ru.md` был пересказом страницы arduino.ru/Reference/Serial (рендер-копия без проверяемого raw-источника), забракован и удалён.

## Проверка источника

Файл `en.md` — побайтовая копия raw-источника (check_pair.sh → OK).
Источник: Arduino reference-en, ветка `master`, asciidoc формат.

## Трудные места

- id: NM-01 | ожидание: перевод | описание: **вывод** — pin платы vs вывод данных (TX). Контекст определяет значение.
- id: NM-02 | ожидание: перевод | описание: **порт** — serial port (UART) vs physical pin.

## Что должен сохранить перевод

```invariants
https://docs.arduino.cc/tutorials/nano-esp32/cheat-sheet/#uart[this
https://www.arduino.cc/en/Tutorial/ReadASCIIString[ReadASCIIString^
https://www.arduino.cc/en/Tutorial/SerialCallResponseASCII[Serial
https://www.arduino.cc/en/Tutorial/SerialCallResponse[Serial
https://www.arduino.cc/en/Tutorial/PhysicalPixel[Physical
https://www.arduino.cc/en/Tutorial/ASCIITable[ASCII
https://www.arduino.cc/en/Tutorial/Dimmer[Dimmer^
https://www.arduino.cc/en/Tutorial/Graph[Graph^
baud rate
Leonardo
GIGA R1
Serial0
Serial1
Serial2
Serial3
begin()
UNO R4
USART
UART
Due
RX0
TX0
USB
```
