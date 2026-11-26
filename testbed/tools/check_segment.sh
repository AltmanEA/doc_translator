#!/usr/bin/env bash
# Приёмкаexcerpt'а против локального снапшота: файл обязан быть ЕДИНЫМ
# непрерывным сегментом снапшота (не коллажем секций) и быть чистым по CJK.
#
# Использование:
#   check_segment.sh <локальный_файл> <файл_снапшота_эталона>
#
# Выход: позиция сегмента в снапшоте или NOT CONTIGUOUS (брак), число CJK-строк.
set -u
f="${1:?usage: check_segment.sh <file> <snapshot>}"
s="${2:?usage: check_segment.sh <file> <snapshot>}"
[ -f "$f" ] && [ -f "$s" ] || { echo "нет файла/снапшота" >&2; exit 2; }

python3 - "$f" "$s" <<'EOF'
import sys
f = open(sys.argv[1], encoding="utf-8").read().rstrip("\n").split("\n")
s = open(sys.argv[2], encoding="utf-8").read().rstrip("\n").split("\n")
for i in range(len(s) - len(f) + 1):
    if s[i:i + len(f)] == f:
        print(f"segment: {i+1}..{i+len(f)} of {len(s)} lines")
        break
else:
    print("verdict:   БРАК: NOT CONTIGUOUS (коллаж секций или правки)")
    sys.exit(1)
EOF
rc=$?
cjk=$(grep -cP '[\x{4e00}-\x{9fff}]' "$f" || true)
echo "cjk:       $cjk    # должно быть 0"
[ "$cjk" -ne 0 ] && { echo "verdict:   БРАК: CJK-строки"; exit 1; }
[ $rc -ne 0 ] && exit 1
echo "verdict:   OK"
