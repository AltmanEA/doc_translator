---
spec_version: '1.4'
run_id: programming/05-objects--ru2en--gloss
pair: programming/05-objects
direction: ru2en
glossary: true
repeat: 1
batch_valid: true
valid: false
fail_reason: invariants
I: 0
term_precision: 0.5882352941176471
term_recall: 0.8333333333333334
term_fp_anti: 0
term_fp_declared: 7
T: 0.6896551724137931
T_na: false
W: 163
critical: 0
major: 0
minor: 2
M: 0.94
judge_unresolved_share: 0.0
unresolved_citations: []
drift_count: 0
D_drift: 1.0
QI_diag: 0.0
QI_agg: 0.0
verdict: FAIL
unaccounted:
- цикл по свойствам
blocks:
  A:
    A1: true
    A2: true
    A3: true
    A4: true
    A5: false
    A6: false
    score: 4/6
  B:
    B1: 3
    B2: 3
    B3: 3
    B4: 3
    score: 12/12
  C:
    k: 6
    n: 7
    score: 6/7
    C_na: false
    low_n: false
    items:
    - id: NM-01
      pass: true
    - id: NM-02
      pass: true
    - id: NM-03
      pass: true
    - id: NM-04
      pass: true
    - id: NM-05
      pass: false
    - id: NM-06
      pass: true
    - id: NM-07
      pass: true
  P_run:
    count: 0
    items: []
citations:
- item: M.minor.1
  file: translated.md
  lines: L40
  note: 'Неуклюжая формулировка: each own.'
- item: M.minor.2
  file: translated.md
  lines: L44
  note: Пропущен бэктейк у object; minor.
- item: I.1
  file: translated.md
  lines: L1-L1
  note: 'fenced | var obj = { foo: "bar", baz: 42 };

    console.log(Object.entrie'
- item: I.2
  file: translated.md
  lines: L1-L1
  note: inline_code | `[key, value],`
- item: C.NM-05
  file: translated.md
  lines: L1-L1
  note: '**coerced to objects / приведены к объектам**: термин преобразования типов
    (type coercion).'
fail_reasons:
- invariants
---

## Метрики

Поле | Значение
---- | --------
T | 0.6896551724137931
M | 0.94
QI_diag | 0.0
QI_agg | 0.0
verdict | FAIL
fail_reasons | invariants
W | 163
critical | 0
major | 0
minor | 2
## Блок A

Пункт | Статус
----- | ------
A1 | True
A2 | True
A3 | True
A4 | True
A5 | False
A6 | False

**score: 4/6**
## Блок B

Критерий | Оценка
-------- | ------
B1 | 3
B2 | 3
B3 | 3
B4 | 3

**score: 12/12**
## Блок C

6/7

id | pass
-- | ----
NM-01 | ✓
NM-02 | ✓
NM-03 | ✓
NM-04 | ✓
NM-05 | ✗
NM-06 | ✓
NM-07 | ✓

**score: 6/7**
## P_run

Нарушений: 0

## Цитаты


item | file | lines | note
---- | ---- | ----- | ----
M.minor.1 | translated.md | L40 | Неуклюжая формулировка: each own.
M.minor.2 | translated.md | L44 | Пропущен бэктейк у object; minor.
I.1 | translated.md | L1-L1 | fenced | var obj = { foo: "bar", baz: 42 };
console.log(Object.entrie
I.2 | translated.md | L1-L1 | inline_code | `[key, value],`
C.NM-05 | translated.md | L1-L1 | **coerced to objects / приведены к объектам**: термин преобразования типов (type coercion).
