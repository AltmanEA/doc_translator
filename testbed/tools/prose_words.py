#!/usr/bin/env python3
"""Словарный учёт прозы полигона: слова вне fenced-блоков кода.
Фenced-блоки: ``` и ~~~ (с языком или без). Инлайн-код в `...` считается
прозой — это осознанно: идентификаторы в тексте — часть высказывания.
Использование: prose_words.py файл [файл ...]"""
import re, sys

FENCE = re.compile(r"^\s*(```|~~~)")

def prose_words(path):
    out = []
    in_fence = False
    with open(path, encoding="utf-8") as f:
        for line in f:
            if FENCE.match(line):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            out.append(line)
    text = "".join(out)
    # ссылки markdown: учитываем только текст ссылки
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    # HTML-теги разметки курсов (<Tip>, JSX) — не слова прозы
    text = re.sub(r"</?[A-Z][A-Za-z]*[^>]*>", " ", text)
    return len(text.split())

if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(f"{prose_words(p):6d}  {p}")
