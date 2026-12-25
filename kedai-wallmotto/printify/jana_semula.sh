S=/mnt/project-files/resipi/seed/sampel; X=$S/etsy-10dis; T=/tmp/ct
case $1 in
18) node $X/SD018/resipi/r18.js $T/r/SD018 semua S01;;
19) node $X/SD019/resipi/r19.js $T/r/SD019 semua S01;;
22) node $X/SD022/resipi/r22.js $T/r/SD022 semua S03 && python3 $X/SD022/resipi/tekstur.py $T/r/SD022;;
24) node $X/SD024/resipi/r24.js manifesto $T/r/SD024 '#161616' S02 && python3 $X/SD024/resipi/komposit.py $T/r/SD024 SD024 putih;;
26) node $X/SD026/resipi/r24.js pendek $T/r/SD026 '#F1F1F1' S01 && python3 $X/SD026/resipi/komposit.py $T/r/SD026 SD026 hitam;;
27) cp -r $S/SD027/resipi $T/w/27 && cd $T/w/27 && python3 r27.py ayat27.json $T/r/SD027 S02;;
S03|S04) python3 $T/eng/resipi.py jana $S/SD013/font/resipi/SD013F02-$1.json --keluar $T/r/SD013/$1 --nisbah 2:3,3:4,4:5,11:14 --png; python3 $T/eng/resipi.py jana $S/SD013/font/resipi/SD013F02-$1.json --keluar $T/r/SD013/${1}k --nisbah 4:5 --skala 0.5 --png;;
esac > $T/$1.log 2>&1; echo $1 $?
