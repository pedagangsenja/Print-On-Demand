"""Jalan semula 5b (betulkan.py) dan kemasan (kemasan.py) dengan skrip SK terkini, bagi imej yang SUDAH ada dalam
betul/<batch>/ dan final/<batch>/ (Belajar SK: TINDAKAN uji_semula selepas gabung cawangan, 28 Nov 2026).
Gaya (S1-S6) dan warna C diambil daripada info.json kemasan lama, jadi hanya versi skrip yang berubah.
Guna: python3 ulang_sk.py <batch final> [...]   (cth. v12-cpu-ref6; v12-cpu-sk07 memakai betul/v12-cpu)
"""
import json, os, re, subprocess, sys
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
BETUL = {"v12-cpu-sk07": "v12-cpu"}


def jalan(cmd):
    r = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip().splitlines()[-1:] if (r.stdout + r.stderr).strip() else []


def batch(fb):
    bb = BETUL.get(fb, fb)
    # 5b: setiap imej dalam betul/<bb>/<model>/ dijalankan semula daripada raw/<bb>/<model>/
    kump = defaultdict(list)
    for m in sorted(os.listdir(os.path.join(HERE, "betul", bb))):
        d = os.path.join(HERE, "betul", bb, m)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            mm = re.match(r"(K\w+?)([A-Za-z])_s\d+\.png$", f)
            raw = os.path.join("raw", bb, m, f)
            if mm and os.path.exists(os.path.join(HERE, raw)):
                kump[(m, mm[1])].append(raw)
    n5 = 0
    for (m, kid), fs in kump.items():
        rc, _ = jalan(["python3", "skrip/betulkan.py", kid, os.path.join("betul", bb, m)] + fs)
        n5 += len(fs) if rc == 0 else 0
    # kemasan: setiap folder final/<fb>/<model>_<ID>_s<N>[_Cxxx]/ dijana semula dengan gaya + warna yang sama
    kk = defaultdict(list)
    for nm in sorted(os.listdir(os.path.join(HERE, "final", fb))):
        mm = re.match(r"([a-z0-9]+)_(K\w+?)([A-Za-z])_s(\d+)(?:_(C\d+|HP))?$", nm)
        info = os.path.join(HERE, "final", fb, nm, "info.json")
        if not mm or not os.path.exists(info):
            continue
        m, kid, aid, s, c = mm.groups()
        src = os.path.join("betul", bb, m, f"{kid}{aid}_s{s}.png")
        if os.path.exists(os.path.join(HERE, src)):
            kk[(kid, aid, json.load(open(info)).get("style") or "S3", c)].append(src)
    n6, gagal = 0, []
    for (kid, aid, st, c), fs in kk.items():
        cmd = ["python3", "skrip/kemasan.py", kid, aid, st, os.path.join("final", fb)] + fs + (["--warna", c] if c else []) + ["--sizes", "18x24"]
        rc, ekor = jalan(cmd)
        if rc == 0:
            n6 += len(fs)
        else:
            gagal.append((kid + aid, c, ekor))
    print(f"{fb}: 5b {n5} imej, kemasan {n6} imej, gagal {len(gagal)} {gagal[:3]}", flush=True)


if __name__ == "__main__":
    for b in sys.argv[1:]:
        batch(b)
