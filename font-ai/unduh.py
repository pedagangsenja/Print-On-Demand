"""Muat turun fail besar Hugging Face dengan 12 sambungan serentak (15 GB dalam ~35 saat), pustaka standard sahaja.

guna: python3 unduh.py <repo> <versi> <fail> <folder>
Dipanggil sebelum pip siap, supaya muat turun model dan pemasangan berjalan serentak.
"""
import concurrent.futures
import os
import sys
import time
import urllib.request

BAHAGIAN = 128 << 20


def unduh(repo, versi, fail, folder):
    keluar = os.path.join(folder, fail)
    if os.path.exists(keluar):
        return keluar
    os.makedirs(os.path.dirname(keluar), exist_ok=True)
    url = f"https://huggingface.co/{repo}/resolve/{versi}/{fail}"
    with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=60) as r:
        besar = int(r.headers["Content-Length"])
    fd = os.open(keluar + ".separa", os.O_RDWR | os.O_CREAT)
    os.ftruncate(fd, besar)

    def ambil(a):
        b = min(a + BAHAGIAN, besar)
        for cuba in range(8):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"Range": f"bytes={a}-{b - 1}"}), timeout=30) as r:
                    p = a
                    while potong := r.read(4 << 20):
                        p += os.pwrite(fd, potong, p)
                if p == b:
                    return
            except OSError:
                time.sleep(1 + cuba)
        raise RuntimeError(f"gagal {fail} pada {a}")
    with concurrent.futures.ThreadPoolExecutor(12) as pool:
        list(pool.map(ambil, range(0, besar, BAHAGIAN)))
    os.close(fd)
    os.rename(keluar + ".separa", keluar)
    return keluar


if __name__ == "__main__":
    t = time.time()
    f = unduh(*sys.argv[1:5])
    print(f, round(os.path.getsize(f) / 1e9, 1), "GB", round(time.time() - t), "s")
