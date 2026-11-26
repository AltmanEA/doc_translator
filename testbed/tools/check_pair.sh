#!/usr/bin/env bash
# Приёмка пары из полигона: проверка, что файл является дословной копией
# (подмножеством строк) источника, и чист по CJK.
#
# Использование:
#   check_pair.sh <локальный_файл> <URL_источника_в_raw>
#
# Выход: числа «добавленных» строк (должно быть 0) и «удалённых» (допустимо),
# число CJK-строк (должно быть 0). Ненулевые «добавленные» = файл переписан
# относительно источника, пара бракуется (см. testbed/README.md, «Приёмка»).
#
# Код для приёмки — инструмент, не шаг конвейера: агент здесь не нужен.

set -u

if [ $# -ne 2 ]; then
  echo "usage: $0 <file> <raw_source_url>" >&2
  exit 2
fi

file="$1"
url="$2"

[ -f "$file" ] || { echo "нет файла: $file" >&2; exit 2; }

scratch="${SCRATCH_DIR:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)/.scratch}/checks"
mkdir -p "$scratch"
tmp="$scratch/$(basename "$file").src.$$"

if ! curl -sSfL -A "Mozilla/5.0" -o "$tmp" "$url"; then
  echo "НЕ ЗАГРУЗИЛОСЬ: $url" >&2
  rm -f "$tmp"
  exit 3
fi

added=$(diff "$tmp" "$file" | grep -c '^> ')
removed=$(diff "$tmp" "$file" | grep -c '^< ')
cjk=$(grep -cP '[\x{4e00}-\x{9fff}]' "$file" || true)

verdict="OK"
[ "$added" -ne 0 ] && verdict="БРАК: $added строк нет в источнике (переписано/дописано)"
[ "$cjk" -ne 0 ] && verdict="$verdict; БРАК: CJK-строки: $cjk"

echo "file:      $file"
echo "source:    $url"
echo "bytes:     $(wc -c < "$file") (source $(wc -c < "$tmp"))"
echo "added:     $added   # строк файла, отсутствующих в источнике; должно быть 0"
echo "removed:   $removed # строк источника, выброшенных из файла; допустимо (усечение)"
echo "cjk:       $cjk    # должно быть 0"
echo "verdict:   $verdict"

rm -f "$tmp"
case "$verdict" in
  OK) exit 0 ;;
  *) exit 1 ;;
esac
