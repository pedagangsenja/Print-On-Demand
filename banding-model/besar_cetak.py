"""Lettering AI hitam putih -> fail cetak 7200 px lebar (2:3 = 24x36 inci, 300 DPI, sRGB) dengan garis berus kekal.

1. Kandinsky ImageSR 2.0 Flash (MIT) besarkan 4x di CPU: ~16 minit bagi 768x1152 pada 4 teras Intel AMX.
2. Garis luar huruf diambil pada had 0.5, garis berus DI DALAM huruf pada had lebih tinggi, kemudian potrace.
   Had berus 0.77 = terang huruf hampir sama dengan imej asal; naikkan = lebih banyak garis berus.

guna:  besar_cetak.py <masuk.png> <awalan keluar> [had berus=0.77] [gambar 4x sedia ada]
hasil: <awalan>_4x.png, <awalan>.svg (huruf sahaja, tanpa latar), <awalan>.png (semak dengan qc/skrip/semak_fail_cetak.py)
perlu: potrace; opencv-python-headless + pakej dalam .github/workflows/banding-model.yml;
       KANDINSKY_KOD   = folder yang mengandungi kandinsky_image_sr/ (Space kandinskylab/Kandinsky-ImageSR-2.0-Demo, sha b67e076e)
       KANDINSKY_MODEL = kandinskylab/Kandinsky-ImageSR-2.0-Flash, sha 18fa6a87 (4.1 GB)"""
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageCms

LEBAR = 7200


def besar(masuk, keluar):
    sys.path.insert(0, os.environ["KANDINSKY_KOD"])
    import torch
    from diffusers import AutoencoderKL
    from kandinsky_image_sr import KandinskyImageSRBakedTransformer3DModel, KandinskyImageSRPipeline

    model, jenis = os.environ["KANDINSKY_MODEL"], torch.bfloat16
    paip = KandinskyImageSRPipeline(
        transformer=KandinskyImageSRBakedTransformer3DModel.from_pretrained(model + "/transformer", torch_dtype=jenis),
        vae=AutoencoderKL.from_pretrained(model + "/vae", torch_dtype=jenis))
    paip(masuk, upscale_factor=4).images[0].save(keluar)


def bulat(n):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))


def vektor(gambar, awalan, had):
    g = cv2.imread(gambar, 0).astype(np.float32)
    latar_cerah = np.median(np.r_[g[:6].ravel(), g[-6:].ravel(), g[:, :6].ravel(), g[:, -6:].ravel()]) > 128
    if latar_cerah:
        g = 255 - g
    lo, hi = np.percentile(g[::4, ::4], 25), np.percentile(g[::4, ::4], 99.3)
    tinggi = round(LEBAR * g.shape[0] / g.shape[1])
    f = cv2.resize(np.clip((g - lo) / (hi - lo), 0, 1), (LEBAR, tinggi), interpolation=cv2.INTER_CUBIC)
    f = cv2.GaussianBlur(f, (0, 0), 1.0)

    luar = (f > .5).astype(np.uint8)
    penuh = cv2.morphologyEx(luar, cv2.MORPH_CLOSE, bulat(25))
    _, label, stat, _ = cv2.connectedComponentsWithStats(penuh)
    coretan = (stat[:, cv2.CC_STAT_AREA] > 150 ** 2)[label]  # titik percikan (bawah ~0.5 inci) dibiar padat
    dalam = coretan & (cv2.erode(penuh, bulat(17)) > 0)  # jauh dari tepi: tebal huruf tidak berubah
    puncak = cv2.dilate(f, np.ones((61, 61), np.uint8))  # terang setempat: coretan kelabu sekata tidak jadi berlubang
    huruf = luar & ~(dalam & (f < had * puncak))

    pbm = b"P4\n%d %d\n" % (LEBAR, tinggi) + np.packbits(huruf, axis=1).tobytes()
    potrace = ["potrace", "-t", "20", "-a", "1.1", "-O", "0.4", "-o"]
    subprocess.run([*potrace, awalan + ".svg", "-b", "svg", "-"], input=pbm, check=True)
    subprocess.run([*potrace, awalan + ".pgm", "-b", "pgm", "-r", "72", "-"], input=pbm, check=True)
    x = cv2.imread(awalan + ".pgm", 0)  # potrace: huruf hitam atas putih
    os.remove(awalan + ".pgm")
    if not latar_cerah:
        x = 255 - x
    icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    Image.merge("RGB", [Image.fromarray(x)] * 3).save(awalan + ".png", dpi=(300, 300), icc_profile=icc)


if __name__ == "__main__":
    masuk, awalan = sys.argv[1:3]
    had = float(sys.argv[3]) if len(sys.argv) > 3 else .77
    empat = sys.argv[4] if len(sys.argv) > 4 else awalan + "_4x.png"
    if len(sys.argv) <= 4:
        besar(masuk, empat)
    vektor(empat, awalan, had)
    print(awalan + ".png")
