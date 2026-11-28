# Ранбук: прогон батча оценивания (гибридная модель)

Документ описывает, как **агент-оркестратор** выполняет batch по SPECIFICATION §4:
механику делают скрипты `testbed/eval/`, а запуск конвейера `translate-document`,
Судьи и B-оценщика выполняет агент через субагентов. Скрипты LLM не вызывают.

## 0. Инварианты (нарушение = §8)

- Конвейер получает **только** `work/<run-id>/source` и (в gloss) `work/<run-id>/glossary`.
  `NOTES.md`, `manifest.md`, эталоны, allowlist и файлы других доменов в work-каталог
  не кладутся никогда (§8.1, §1.1).
- Перевод — **только** через скилл `translate-document` с явным `--direction` (§8.6).
- Судья и B-оценщик — `temperature = 0`, промпты фиксированы
  (`testbed/eval/judge_prompt.md`, `b_prompt.md`), их нельзя менять в середине batch (§8.7).
- `runs/` после закрытия не правится (§8.2); `work/` — временный (§8.3).

## 1. Подготовка batch

```bash
python3 testbed/eval/manifest_gen.py --check   # манифест актуален? иначе перегенерировать
```

Определить ревь и dirty (`git status --porcelain`, включая untracked). На `-dirty`
full-batch запрещён (§8.9); smoke/targeted допустимы с `diff.patch`
(`git add -N .agents/ && git diff HEAD -- .agents/` — сохранить в каталог batch).

Каталог batch создаёт `batch.next_batch_dir(runs_root, version, date_utc)`
(`runs/<version>--<YYYY-MM-DD>[--K]/`, UTC, не перезаписывает).

## 2. Один прогон (шаги §4.1–4.8) — роль агента

Для каждого `PlannedRun` из `batch.plan_batch(rows, batch_type, ...)`:

1. **Pre-flight** — `runner.run_one(...)` сам зовёт `check_pair.sh`; пропуск фиксируется
   в записи `runs[]` (`status: skipped`), конвейер не запускается.
2. `runner.prepare_work()` создаёт `work/<run-id>/` с копиями `source` (+ `glossary`).
3. **Запуск конвейера (агент!)** — это реализация `Invoker.run_pipeline`:
   агент порождает скилл `translate-document` с указанием каталога
   `work/<run-id>/` и **обязательным** `--direction <ru2en|en2ru>` (контент-файл —
   `source`, глоссарий — `glossary`, см. `references/artifacts.md`).
   - Таймаут всего прогона — `timeout_min` (мета batch); по истечении — `(False, 'timeout')`.
   - Сбой субагента/отказ шага — `(False, 'error')`.
   - Успех шагов — `(True, None)`; отсутствие артефактов проверит и при необходимости
     повторит `runner.run_one` (до `retries_max`, §4.6). Качество перевода повтором
     не лечится — только инфраструктурные сбои.
4. `runner.run_one` переносит каталог в `runs/<batch>/<run-id>/`
   (`source → source.md`, `glossary → glossary.txt`), фиксирует `inputs`/`eval_inputs`,
   проверяет изоляцию (§1.1 → `p_violations`), удаляет `work/`.

Адаптер invoker'а для агента — псевдокод:

```python
class AgentInvoker:
    def run_pipeline(self, work_dir, *, direction, glossary, timeout_min):
        # агент: subagent(skill="translate-document",
        #   prompt=f"Переведи {work_dir}/source в {work_dir}/translated.md, "
        #          f"каталог запуска {work_dir}, --direction {direction}, "
        #          f"контракты: .agents/skills/translate-document/references/contracts/")
        # дождаться classified.md, decisions.md, translated.md, check-report.md
        # (шаги конвейера создаёт сам скилл; агент только ждёт и не правит)
        ...
        return (ok, crash_reason)
```

## 3. Оценка (шаг §4.9) — роль агента как Судьи и B-оценщика

`evaluate.evaluate_run(repo_root, pair, direction=..., glossary=..., repeat=...,
run_dir=..., invoker=AgentEvalInvoker(...))` — вся математика в скриптах
(`invariants`, `term_f1`, `judge`, `b_scorer`, `metrics`); агент поставляет ответы:

- **run_judge**: агент порождает субагента-судью со строго системным промптом
  `testbed/eval/judge_prompt.md`, вход — оригинал полигона и `translated.md`
  **с нумерацией** (`number_lines.py`), направление, эталонная база терминов
  (`terms_text`, который передаст `evaluate_run`). Ответ — JSON по
  `judge_contract.md` **дословно** (точные спаны!). Агент возвращает сырую строку;
  разрешение цитат, пороги и один повтор (при >20 % неразрешённых) делает `judge.py`.
  Судья не штрафтует терминологию как категорию и инварианты (гейт I) — см. промпт.
- **run_b**: то же по `b_prompt.md` + `b_contract.md`; вход включает **эталон**
  (парный файл полигона); `NOTES.md`/manifest не передаются. no-reference →
  `B_na`, вызова нет.
- **run_c**: проверка трудных мест NOTES: для каждой позиции `pass/fail` с цитатой
  (спани по оригиналу), формат `[{'id','pass','note','source_span'}]`.

`evaluate.write_grade(run_dir, fm)` валидирует front matter (Приложение A) и пишет
`grade.md`.

## 4. Batch целиком

`batch_pipeline.run_batch(...)` выполняет §4.10: проход 1 → триггер шума
(список пар берётся из `compare` предыдущего сравнения; без базы — пусто) →
проход 2 (`--r2/--r3`, представители по медиане QI_agg) → `batch.md`, `meta.json`,
предварительные `summary.md`/`compare.md`.

Затем `close.close_batch(runs_root, batch_dir)` (см. §5). Если он вернул
`needs_noise` — это не ошибка, а штатный цикл §7 (триггер стал известен только
после сравнения с базой): догони шум в ТОМ ЖЕ незакрытом batch — для каждой
пары из `needs_noise` выполни `runner.run_one(..., repeat=2|3)` и
`evaluate.evaluate_run(...)`, обновив `meta.json` (перезапись `write_meta`), и позвать `close_batch` снова. Новый batch-каталог
для шума НЕ создаётся (`run_batch` с той же version/date создал бы суффикс
`--K` — это другой batch, так не делать).

## 5. Закрытие (§6, строгий порядок) — `close.close_batch`

Один вызов выполняет весь порядок; нарушение порядка невозможно механически:

1. Двухпроходный пайплайн завершён, все `grade.md` на месте.
2. Финальные `summary.md` (`report.make_summary`, `preliminary: false`) и
   `compare.md` (`compare_runs.make_compare` против базы — последнего `closed`
   batch того же типа и другой версии; нет базы → стаб `no base`).
3. Шум (§7): если `compare` дал `noise_trigger`, а в batch нет `--r2/--r3` —
   закрытие ОТКАЗЫВАЕТСЯ (`{'closed': False, 'needs_noise': [...]}`); оркестратор
   обязан догнать прогон `run_batch(..., noise_trigger=...)` и позвать close снова.
   Отказ — до хешей и INDEX, поэтому дополнять batch законно (§8.2 не нарушен).
4. `batch_valid` из `meta.json` решает статус: `closed` / `invalid`.
5. `hashes.json` — ПОСЛЕ финальных summary/compare (`verify_batch.write_hashes`).
6. Строка в `runs/INDEX.md` (`render_index_row` + `append_index`): версия, rev,
   тип, дата UTC, статус, mean `QI_agg` (по представителям), PASS-доля, каталог.
   Нет строки — batch не закрыт. Строка = закрытие.

Коммит batch в git — следующий шаг после `close_batch` вернулся `closed: True`.

Решение о выпуске (§7) принимает lead QA по `summary.md` + `compare.md`; PASS-вердикт
прогона сам по себе выпуск не означает. Предварительный gate: full-batch `closed`,
FAIL-доля = 0, нет сигналов регресса, средний B ≥ 8/12 на парах с эталоном.

### Проверка целостности закрытых batch (§9, CI)

```bash
python3 testbed/eval/verify_batch.py runs/<version>--<date>   # exit 0 = цело
```

Расхождение хешей или правка файлов после закрытия (§8.2) → статус `revoked`
+ `addendum_*.md` с причиной (аддендумы в хеши не входят, вердикты не меняют);
batch исключается из баз сравнения и выпуска.

## 6. Диагностика отказов

- Прогон `crashed` → смотреть `work/` (если жив) и `check-report.md`; артефакты
  промежуточных шагов не удаляются до конца запуска.
- `judge_unresolved` → доли неразрешённых цитат в `grade.md` (`judge_unresolved_share`,
  `unresolved_citations[]`); частые причины — пересказ вместо точного спана.
- Регрессии пар → `compare_pair.sh` (diff артефактов двух batch).
- Все числа и формулы — только из SPECIFICATION; ручной правки оценок нет (§8.4).

## 7. CI-гейты и анкеровка (§9)

Три standalone-гейта (exit 0 = чисто, 1 = найдены проблемы; каждый печатает
отчёт построчно). Вызываются оркестратором/хуком вручную — platform-файлы
(GitHub Actions и т. п.) сознательно не заводим до договорённости о репозитории.

```bash
# CI полигона — каждый коммит в testbed/ (пути smoke, манифест/no-reference,
# строгий TSV glossary/NOTES, allowlist обоих уровней, контракты, фикстура скриптов).
python3 testbed/ci/check_testbed.py [--repo-root PATH]

# CI целостности — каждый коммит в runs/ (хеши, строки INDEX, meta.json, §8.9 -dirty).
python3 testbed/ci/check_integrity.py [--runs-root PATH]

# Анкеровка Судьи — каждый релиз Судьи: самосогласованность gold_judgements.md
# (при «идеальном судье» ΔM≈0 и неразрешённые ≤ 5 %). Реальный прогон Судьи
# по gold делает оркестратор через gold.judge_gold(pair, judge_fn) + compare_pair
# + check_anchoring (пороги §9: ≤5 % severity, |ΔM| ≤ 0.03, неразрешённые ≤ 5 %).
python3 testbed/eval/gold.py [--gold testbed/gold_judgements.md]
```

`gold_judgements_hash` попадает в `meta.json` (см. `meta.collect_meta`,
`gold_judgements_hash`). Анкеровка — по `testbed/gold_judgements.md`
(≥ 10 пар; сейчас 12); все фикстуры — внутри `gold_judgements.md`.

### Долг полигона: закрыт

Ранее `check_testbed.py` **не проходил** на реальном полигоне: мастер-глоссарии
доменов (`testbed/domains/<domain>/glossary.txt`) лежали в формате по умолчанию
`термин (перевод) определение`, тогда как §10 и Приложение B требуют строгий TSV
(`src⇥tgt⇥alts⇥anti⇥src_alts`, разделитель — табуляция U+0009). Все 5 доменных
файлов браковал `glossary_parse.parse_file`.

Долг снят: все 369 записей (5 доменов) сконвертированы в строгий TSV. Разбор
оказался детерминированным (в `src`/`tgt` скобок нет, каждая строка формата
`термин (перевод) определение` разбирается однозначно), поэтому конвертацию
выполнил скрипт, а не агент (AGENTS.md §2.2).

Тонкость: в строгом TSV **нет колонки для определения**, а определения в
формате по умолчанию — каноническое пояснение смысла термина (agents.md §2.4),
нужное переводчику. Они **сохранены** комментариями `# <src> — <определение>`
внутри того же `glossary.txt`: парсер (§10) легально их игнорирует, а конвейер
в условии `gloss` получает `glossary.txt` целиком и видит пояснение. Колонки
`alts`/`anti`/`src_alts` при конвертации пустые — их заполняет ведущий глоссарий
вручную (списки через `;`).

Сейчас все три гейта зелёные: `check_testbed.py` → 0, `check_integrity.py` → 0,
`gold.py` → 0. Доменные allowlist'ы (§11 требует оба уровня) созданы пустыми —
при необходимости пополняются токенами, не переводимыми в прозе.
