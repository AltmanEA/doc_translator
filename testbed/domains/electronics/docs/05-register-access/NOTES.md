# NOTES — Port Manipulation — управление регистрами портов Atmega

## Происхождение

| Версия | URL источника | Автор/проект | Лицензия | Дата обращения |
|---|---|---|---|---|
| en | <https://raw.githubusercontent.com/arduino/docs-content/main/content/retired/08.hacking/01.software/PortManipulation/content.md> | Arduino LLC, docs-content, ветка `main`, retired раздел | CC BY-SA 4.0 | 2026-11-25 |
| ru | **отсутствует** | — | — | — |

**Статус:** `status: no-reference (en)`. Официального переведённого документа не существует. Ранее существовавший `ru.md` был пересказом страницы arduino.ru/Tutorial/Upravlenie_portami_cherez_registry (рендер-копия без проверяемого raw-источника), забракован и удалён.

Источник помечен как **retired** — не поддерживается и не обновляется.

## Проверка источника

Файл `en.md` — побайтовая копия raw-источника (check_pair.sh → OK).
Источник: Arduino docs-content, ветка `main`, формат Markdown.

## Трудные места

**Имена регистров — ключевой объект перевода:**
- PORTD, PORTB, PORTC, DDRD, DDRB, DDRC, PIND, PINB — имена регистров микроконтроллера. Не переводить ни в коем случае. В тексте они встречаются латиницей.
- DDRx — Data Direction Register. Буква x заменяется именем порта (B, C, D).
- RX — receive line serial port. В тексте: «Pins 0 & 1 are used for serial communications... Pin 0 is the receive line (RX)».
- PB0 — имя физического pina на чипе ATMega.

**Единицы и номиналы:**
- Напряжение: «5 volts» ↔ «5 В».
- Частота: «16MHz» (EN) ↔ «16 МГц» (RU). Латинское MHz не должно быть заменено на кириллическое МГц и наоборот.

**Символы и операторы:**
- `|=` — оператор присваивания с побитовым ИЛИ. `PORTB |= B1100;` — не должен изменяться.
- `|` — побитовое ИЛИ.
- `B11111110` — битовые константы в двоичном представлении. Не трогать.
- `<<`, `>>`, `&`, `~` — побитовые операторы.

**Аббревиатуры и акронимы:**
- i/o — input/output.
- flash memory — EN: "fitting in flash memory" ↔ RU: "флэш-память".

**Омонимы:**
- **вывод** — pin платы (контакт), output (выходной сигнал), lead (вывод компонента). В данном тексте преобладает pin/contact.
- **порт** — physical port контроллера (PORTB/D/C) vs communication port (serial port).
- **регистр** — hardware register (DDR, PORT) vs data register (структурный термин).
- **бит** — binary bit (0 или 1) vs разряд АЦП. В этом документе только binary bit.
- **такт** — clock cycle (машина выполнения инструкции).
- **вход / выход** — input/output pin direction.

**Числа с форматированием:**
- «16MHz» (без пробела, EN) ↔ «16 МГц» (с пробелом, RU).
- Комментарии к коду: `// sets digital pins 7,5,3 HIGH` — запятая без пробела.

## Что должен сохранить перевод

1. Все имена регистров: PORTD, PORTB, PORTC, DDRD, DDRB, DDRC, PIND, PINB — строго латиницей.
2. Все битовые константы: `B11111110`, `B11111100`, `B10101000`, `B1100` — двоичное представление.
3. Операторы побитовых операций: `|=`, `|` — точное сохранение.
4. Названия плат: ATmega8, ATmega168, ATmega328p, Uno, Nano, Mini.
5. Частоту: 16 МГц / 16MHz.
6. Время: несколько микросекунд / fractions of a microsecond.
7. Имена функций Arduino: `digitalRead()`, `digitalWrite()`, `pinMode()`.
8. Константы уровня: HIGH, LOW.
9. Пины: цифровые 0–13, аналоговые 0–5, физические PB0.
10. Напряжения: 5 В / 5 Volts.
11. Ссылку `lib/targets/arduino/wiring.c` — путь к файлу.
12. Термин «flash memory» / «флэш-память» — не путать с EEPROM.
