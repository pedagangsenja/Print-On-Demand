"""API GitHub + rebut satu bahagian kerja. guna: rebut.py <slot> -> BAHAGIAN=<b> dalam $GITHUB_ENV (tiada jika semua sudah diambil)

Slot menulis status commit "ambil_<b>"; tuntutan yang terawal menang. Slot lebih banyak daripada bahagian kerana
kebanyakan mesin GitHub ber-CPU perlahan dan terus keluar. KERJA_SHA = commit yang memegang senarai kerja; run tambahan
(tambah.json) menggunakan commit asal supaya semua mesin berkongsi satu senarai tuntutan.
"""
import json
import os
import sys
import time
import urllib.request

SHA = os.environ.get("KERJA_SHA") or os.environ.get("GITHUB_SHA")


def api(laluan, data=None):
    r = urllib.request.Request(f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/{laluan}", json.dumps(data).encode() if data else None,
                               {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "Accept": "application/vnd.github+json"})
    for cuba in range(5):
        try:
            with urllib.request.urlopen(r, timeout=60) as x:
                return json.load(x)
        except OSError as e:
            print("cuba lagi", laluan.split("/")[0], e, flush=True)
            time.sleep(15 * (cuba + 1))
    raise SystemExit("GitHub API gagal 5 kali; berhenti")


def tuntutan():
    """{bahagian: slot yang terawal menuntutnya}"""
    d, i = {}, 1
    while True:
        x = api(f"commits/{SHA}/statuses?per_page=100&page={i}")
        for s in x:
            if s["context"].startswith("ambil_"):
                d.setdefault(int(s["context"][6:]), []).append((s["id"], s["description"]))
        if len(x) < 100:
            return {k: min(v)[1] for k, v in d.items()}
        i += 1


def rebut(slot, m):
    while True:
        ada = tuntutan()
        b = next((i for i in range(m) if i not in ada), None)
        if b is None:
            return None
        api("statuses/" + SHA, {"state": "pending", "context": f"ambil_{b}", "description": slot})
        time.sleep(4)
        if tuntutan().get(b) == slot:
            return b


if __name__ == "__main__":
    b = rebut("slot-" + sys.argv[1], json.load(open("pusingan.json"))["bahagian"])
    print("bahagian", b)
    if b is not None:
        open(os.environ["GITHUB_ENV"], "a").write(f"BAHAGIAN={b}\n")
