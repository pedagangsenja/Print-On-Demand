#!/bin/bash
# Jana semula 8 design demo Wallmotto: render 5 nisbah -> fail cetak bleed.
set -e
S=/mnt/project-files/resipi/seed/sampel; X=$S/etsy-10dis; T=/tmp/ct; K=$T/skrip
mkdir -p $T/r
node $X/SD019/resipi/r19.js $T/r/SD019 semua S01 >/dev/null
node $X/SD022/resipi/r22.js $T/r/SD022 semua S03 >/dev/null && python3 $X/SD022/resipi/tekstur.py $T/r/SD022 >/dev/null
node $X/SD024/resipi/r24.js manifesto $T/r/SD024 '#161616' S02 >/dev/null && python3 $X/SD024/resipi/komposit.py $T/r/SD024 SD024 putih >/dev/null
node $X/SD026/resipi/r24.js pendek $T/r/SD026 '#F1F1F1' S01 >/dev/null && python3 $X/SD026/resipi/komposit.py $T/r/SD026 SD026 hitam >/dev/null
(cd $S/SD027/resipi && python3 r27.py ayat27.json $T/r/SD027 S02 >/dev/null)
for s in S03 S04; do
 python3 $T/eng/resipi.py jana $S/SD013/font/resipi/SD013F02-$s.json --keluar $T/r/SD013/$s --nisbah 2:3,3:4,4:5,11:14 --png >/dev/null
 python3 $T/eng/resipi.py jana $S/SD013/font/resipi/SD013F02-$s.json --keluar $T/r/SD013/${s}k --nisbah 4:5 --skala 0.5 --png >/dev/null
done
echo render siap
