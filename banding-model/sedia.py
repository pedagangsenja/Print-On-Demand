"""kerja.json -> matriks Actions, atau tuntut satu kerja untuk mesin ini.

guna: sedia.py matriks             -> satu baris JSON untuk $GITHUB_OUTPUT
      kerja.json: {"slot": 5, "kerja": [[model, "kod,kod"], ...]} atau {"slot": 5, "model": m, "mesin": 15, "senarai": "semua" | [kod, ...]}
      sedia.py tuntut <nama> <slot> -> "OK=1" jika mesin ini cukup laju dan kerja belum diambil

Mesin percuma GitHub datang dengan CPU rawak. Tanpa arahan bf16 dalam CPU (EPYC lama) satu gambar mengambil masa
berjam-jam, jadi setiap kerja diberi beberapa slot: slot 1 hingga 6 menunggu Intel AMX (AMD 2 kali lebih lambat untuk FLUX 3), slot lain menerima AVX512-BF16.
"""
import json
import os
import sys

if sys.argv[1] == "matriks":
    with open("banding-model/kerja.json") as f:
        k = json.load(f)
    if "senarai" in k:  # satu model, semua ayat dalam senarai.txt (atau kod yang diberi) dibahagi kepada beberapa mesin
        sys.path.insert(0, "banding-model")
        from arahan import AYAT
        kod = [x for x in AYAT if x.startswith("U")] if k["senarai"] == "semua" else k["senarai"]
        k["kerja"] = [[k["model"], ",".join(kod[i::k["mesin"]])] for i in range(k["mesin"])]
    print(json.dumps({"include": [{"model": m, "kod": a, "slot": s} for s in range(1, k["slot"] + 1) for m, a in k["kerja"]]}))
else:
    from hantar import api
    nama, slot = sys.argv[2], int(sys.argv[3])
    cpu = open("/proc/cpuinfo").read()
    laju = "amx_bf16" in cpu or (slot > 6 and "avx512_bf16" in cpu)
    if laju and not any(s["context"] == "ambil_" + nama for s in api(f"commits/{os.environ['GITHUB_SHA']}/statuses?per_page=100")):
        api("statuses/" + os.environ["GITHUB_SHA"], {"state": "pending", "context": "ambil_" + nama, "description": f"slot {slot}"})
        print("OK=1")
