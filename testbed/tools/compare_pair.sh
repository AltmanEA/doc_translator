#!/usr/bin/env bash
# Структурное сравнение пары ru.md/en.md полигона.
# Печатает факты, на которые должен опираться NOTES: заголовки, код-блоки,
# условия фреймворка, маркеры, расхождения списков. Никаких трактовок — только grep.
#
# Использование: compare_pair.sh <каталог_пары>   (содержит en.md и ru.md)
# Секции, помеченные "!! в ru НЕТ" / "!! в en НЕТ", — кандидат на «Совпадение пар».

set -u
d="${1:?usage: compare_pair.sh <pair_dir>}"
en="$d/en.md"; ru="$d/ru.md"
[ -f "$en" ] && [ -f "$ru" ] || { echo "нет en.md/ru.md в $d" >&2; exit 2; }

sec() { echo; echo "## $*"; }

sec "размеры"
echo "en: $(wc -c <"$en") байт, $(wc -l <"$en") строк, слов~$(wc -w <"$en")"
echo "ru: $(wc -c <"$ru") байт, $(wc -l <"$ru") строк, слов~$(wc -w <"$ru")"

sec "заголовки en vs ru (по порядку)"
grep -E "^#{1,4} " "$en" > /tmp/.h_en.$$ ; grep -E "^#{1,4} " "$ru" > /tmp/.h_ru.$$
echo "en: $(wc -l </tmp/.h_en.$$)  ru: $(wc -l </tmp/.h_ru.$$)"
paste -d'\t' <(cat /tmp/.h_en.$$) <(cat /tmp/.h_ru.$$ | sed -n '1,'"$(wc -l </tmp/.h_en.$$)"'p') 2>/dev/null | head -60
rm -f /tmp/.h_en.$$ /tmp/.h_ru.$$

sec "код-блоки"
echo "en fenced: $(grep -c '^```' "$en")  ru fenced: $(grep -c '^```' "$ru")"

sec "условия фреймворка (HF-style)"
for pat in "#if fw === 'pt'" "#if fw === 'tf'" FrameworkSwitchCourse; do
  printf "%-24s en:%s ru:%s\n" "$pat" "$(grep -cF "$pat" "$en")" "$(grep -cF "$pat" "$ru")"
done

sec "подозрительное в ru"
cjk=$(grep -cP '[\x{4e00}-\x{9fff}]' "$ru" || true); echo "CJK-строки: $cjk"
echo "латиница подряд (>40, вне URL/кода) — кандидаты неотпереведённого:"
grep -vE '^\s*(//|#|\*)' "$ru" | grep -vE 'http|www\.|`[^`]*[A-Za-z]{5,}[^`]*`' | grep -E '[A-Za-z]{4,}( [A-Za-z]{4,}){6,}' | head -5 | sed 's/^/  | /'

sec "идентичные строки (доля общего)"
common=$(grep -xF -f "$en" "$ru" 2>/dev/null | wc -l)
echo "строк ru, дословно совпадающих с en: $common из $(grep -c . "$ru")"

sec "ключевые маркеры (число вхождений en | ru)"
markers=$(grep -oE '\{\{[A-Za-z]+\(|\[![A-Z]+\]|<Youtube|<Tip|<Note|<Warning' "$en" | sort -u)
for m in $markers; do
  printf "  %-20s en:%-4s ru:%s\n" "$m" "$(grep -cF "$m" "$en")" "$(grep -cF "$m" "$ru")"
done
# то, что есть только в одной версии
only_en=$(comm -23 <(grep -oE '\{\{[A-Za-z]+\(|\[![A-Z]+\]|<Youtube|<Tip|<Note|<Warning' "$en" | sort -u) <(grep -oE '\{\{[A-Za-z]+\(|\[![A-Z]+\]|<Youtube|<Tip|<Note|<Warning' "$ru" | sort -u))
[ -n "$only_en" ] && echo "!! маркеры только в en: $(echo "$only_en" | tr '\n' ' ')"
only_ru=$(comm -13 <(grep -oE '\{\{[A-Za-z]+\(|\[![A-Z]+\]|<Youtube|<Tip|<Note|<Warning' "$en" | sort -u) <(grep -oE '\{\{[A-Za-z]+\(|\[![A-Z]+\]|<Youtube|<Tip|<Note|<Warning' "$ru" | sort -u))
[ -n "$only_ru" ] && echo "!! маркеры только в ru: $(echo "$only_ru" | tr '\n' ' ')"

sec "URL: набор уникален?"
u_en=$(grep -oE 'https?://[^) ">"`]+' "$en" | sort -u); u_ru=$(grep -oE 'https?://[^) ">"`]+' "$ru" | sort -u)
echo "уникальных URL  en:$(echo "$u_en" | grep -c . )  ru:$(echo "$u_ru" | grep -c .)"
diff <(echo "$u_en") <(echo "$u_ru") | head -14 | sed 's/^/  /'
