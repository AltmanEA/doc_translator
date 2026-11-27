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

- id: NM-01 | ожидание: не-перевод | описание: PORTD, PORTB, PORTC, DDRD, DDRB, DDRC, PIND, PINB — имена регистров микроконтроллера. Не переводить ни в коем случае. В тексте они встречаются латиницей.
- id: NM-02 | ожидание: перевод | описание: DDRx — Data Direction Register. Буква x заменяется именем порта (B, C, D).
- id: NM-03 | ожидание: перевод | описание: RX — receive line serial port. В тексте: «Pins 0 & 1 are used for serial communications... Pin 0 is the receive line (RX)».
- id: NM-04 | ожидание: перевод | описание: PB0 — имя физического pina на чипе ATMega.
- id: NM-05 | ожидание: перевод | описание: Напряжение: «5 volts» ↔ «5 В».
- id: NM-06 | ожидание: перевод | описание: Частота: «16MHz» (EN) ↔ «16 МГц» (RU). Латинское MHz не должно быть заменено на кириллическое МГц и наоборот.
- id: NM-07 | ожидание: не-перевод | описание: `¦=` — оператор присваивания с побитовым ИЛИ. `PORTB ¦= B1100;` — не должен изменяться.
- id: NM-08 | ожидание: не-перевод | описание: `¦` — побитовое ИЛИ.
- id: NM-09 | ожидание: не-перевод | описание: `B11111110` — битовые константы в двоичном представлении. Не трогать.
- id: NM-10 | ожидание: не-перевод | описание: `<<`, `>>`, `&`, `~` — побитовые операторы.
- id: NM-11 | ожидание: перевод | описание: i/o — input/output.
- id: NM-12 | ожидание: перевод | описание: flash memory — EN: "fitting in flash memory" ↔ RU: "флэш-память".
- id: NM-13 | ожидание: перевод | описание: **вывод** — pin платы (контакт), output (выходной сигнал), lead (вывод компонента). В данном тексте преобладает pin/contact.
- id: NM-14 | ожидание: перевод | описание: **порт** — physical port контроллера (PORTB/D/C) vs communication port (serial port).
- id: NM-15 | ожидание: перевод | описание: **регистр** — hardware register (DDR, PORT) vs data register (структурный термин).
- id: NM-16 | ожидание: перевод | описание: **бит** — binary bit (0 или 1) vs разряд АЦП. В этом документе только binary bit.
- id: NM-17 | ожидание: перевод | описание: **такт** — clock cycle (машина выполнения инструкции).
- id: NM-18 | ожидание: перевод | описание: **вход / выход** — input/output pin direction.
- id: NM-19 | ожидание: перевод | описание: «16MHz» (без пробела, EN) ↔ «16 МГц» (с пробелом, RU).
- id: NM-20 | ожидание: не-перевод | описание: Комментарии к коду: `// sets digital pins 7,5,3 HIGH` — запятая без пробела.

## Что должен сохранить перевод

```invariants
PORTD = B10101000; // sets digital pins 7,5,3 HIGH
https://arduino.cc/en/Reference/PortManipulation"
http://arduino.cc/en/Hacking/Atmega168Hardware
http://www.arduino.cc/playground/Code/BitMath
lib/targets/arduino/wiring.c
digitalWrite()
digitalRead()
B11111100
B11111110
pinMode()
B1100
|=
```
