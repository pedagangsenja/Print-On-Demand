"""Jana lettering dengan SenseNova-U1.6-8B-MoT (Apache 2.0) + LoRA 4 / 8 langkah, CPU sahaja (mesin 16 GB).

Kenapa laju: tiada VAE, satu token = 32x32 piksel (model lain 16x16) dan 4-8 langkah sahaja.
Berat fp8 (19 GB) dipeta terus dari cakera; setiap lapisan dibuka ke bf16 oleh fp8.c (~7 ms) sebaik sebelum dikira.
Kod model datang dari Space hugging-apps/sensenova-sensenova-u1-5-8b-mot, dikunci pada versi yang sudah dibaca.
"""
import copy
import ctypes
import json
import mmap
import os
import struct
import subprocess
import sys
import warnings

import torch
import torch.nn as nn
import torch.nn.functional as F

from arahan import arahan, benih, saiz
from unduh import unduh

DT = torch.bfloat16
BERAT = ("sensenova/SenseNova-U1.6-8B-MoT-Native", "9b9c8ff526211695daa654342a566c945a1e7b10", "SenseNova-U1.6-FP8-E4M3FN-W8A8.safetensors")
LORA = ("sensenova/SenseNova-U1.6-8B-MoT-LoRAs", "2b75cdcdc11f7dc5f78058c47c3725ccebe77936", "SenseNova-U1.6-8B-MoT-LoRA-{}step-v1.0.safetensors")
KOD = ("hugging-apps/sensenova-sensenova-u1-5-8b-mot", "48d2688c667d403d18bd5fe265dfcd93188f7bf4")
FOLDER = "model/sensenova"
SINI = os.path.dirname(os.path.abspath(__file__))


def pustaka_c():
    so = "/tmp/fp8.so"
    subprocess.run(["gcc", "-O3", "-march=native", "-fopenmp", "-shared", "-fPIC", SINI + "/fp8.c", "-o", so], check=True)
    c = ctypes.CDLL(so)
    c.sedia()
    return c


class Peta:
    """safetensors dipeta baca sahaja: fail lebih besar daripada RAM pun boleh, tiada salinan."""
    JENIS = {"F8_E4M3": torch.float8_e4m3fn, "BF16": torch.bfloat16, "F32": torch.float32}

    def __init__(self, fail):
        with open(fail, "rb") as f:
            self.m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        n = struct.unpack("<Q", self.m[:8])[0]
        self.isi = json.loads(self.m[8:8 + n])
        self.isi.pop("__metadata__", None)
        self.mula = 8 + n

    def __getitem__(self, k):
        v = self.isi[k]
        a, b = v["data_offsets"]
        j = self.JENIS[v["dtype"]]
        return torch.frombuffer(self.m, dtype=j, count=(b - a) // j.itemsize, offset=self.mula + a).view(v["shape"])


class LinearFp8(nn.Module):
    C, KOTAK = None, {}

    def __init__(self, berat, skala, lora):
        super().__init__()
        self.berat, self.skala, self.lora = berat, skala.to(DT).view(-1), lora

    def forward(self, x):
        w = self.KOTAK.get(self.berat.shape)
        if w is None:
            w = self.KOTAK[self.berat.shape] = torch.empty(self.berat.shape, dtype=DT)
        self.C.buka(ctypes.c_void_p(self.berat.data_ptr()), ctypes.c_void_p(w.data_ptr()), ctypes.c_ssize_t(w.numel()))
        y = F.linear(x, w) * self.skala
        if self.lora:
            turun, naik, kuat = self.lora
            y = y + F.linear(F.linear(x, turun), naik) * kuat
        return y


def muat(folder, fail, fail_lora):
    from sensenova_u1.models.neo_unify import NEOChatConfig, NEOChatModel, set_attn_backend
    set_attn_backend("sdpa")
    with open(folder + "/config.json") as f:
        cfg = NEOChatConfig(**json.load(f))
    with torch.device("meta"):
        m = NEOChatModel(cfg)
    m = m.to(DT).eval()
    LinearFp8.C = pustaka_c()
    p, g = Peta(fail), Peta(fail_lora)
    lora = {}
    for k in g.isi:
        if k.endswith(".lora_down.weight"):
            n = k[:-len(".lora_down.weight")]
            lora[n] = (g[k], g[n + ".lora_up.weight"], float(g[n + ".alpha"]) / g[k].shape[0])
    biasa = {}
    for k in p.isi:
        if k + "_scale" in p.isi:
            n = k[:-len(".weight")]
            induk, _, anak = n.rpartition(".")
            setattr(m.get_submodule(induk), anak, LinearFp8(p[k], p[k + "_scale"], lora.pop(n, None)))
        elif not k.endswith("_scale") and k != "language_model.lm_head.weight":
            biasa[k] = p[k].clone()
    assert not lora, list(lora)[:3]
    r = m.load_state_dict(biasa, assign=True, strict=False)
    assert r.missing_keys == ["language_model.lm_head.weight"] and not r.unexpected_keys, r
    for b in m.modules():  # penimbal rotary dibina semula: model tadi dibuat tanpa memori (meta)
        if type(b).__name__ == "Qwen3RotaryEmbedding":
            iv, b.attention_scaling = b.rope_init_fn(b.config, "cpu")
            b.register_buffer("inv_freq", iv, persistent=False)
    return m


def sensenova(kerja, langkah):
    from huggingface_hub import snapshot_download
    from PIL import Image
    from transformers import AutoTokenizer

    from jana import catat
    warnings.filterwarnings("ignore")
    sys.path.insert(0, snapshot_download(KOD[0], repo_type="space", revision=KOD[1], local_dir="sensenova_kod", allow_patterns=["sensenova_u1/*"]))
    d = snapshot_download(BERAT[0], revision=BERAT[1], local_dir=FOLDER, allow_patterns=["*.json", "merges.txt"])
    fail = [unduh(r, v, f.format(langkah), FOLDER) for r, v, f in (BERAT, LORA)]
    catat("dimuat turun")
    m = muat(d, *fail)
    tok = AutoTokenizer.from_pretrained(d)
    # semua arahan dibaca dahulu (cabang teks), supaya cabang imej sahaja yang tinggal dalam RAM semasa menjana
    asal, siap = m._t2i_prefix_forward, {}
    from sensenova_u1.models.neo_unify.modeling_neo_chat import SYSTEM_MESSAGE_FOR_GEN
    for k in {arahan(k): k for k in kerja}.values():
        soalan = m._build_t2i_query(arahan(k), system_message=SYSTEM_MESSAGE_FOR_GEN, append_text="<think>\n\n</think>\n\n<img>")
        ids, indeks, topeng = m._build_t2i_text_inputs(tok, soalan)
        siap[tuple(ids[0].tolist())] = asal(ids, indeks, topeng)
    m._t2i_prefix_forward = lambda ids, indeks, topeng: copy.deepcopy(siap[tuple(ids[0].tolist())])
    catat("arahan dibaca", len(siap))
    for k in kerja:
        y = m.t2i_generate(tok, arahan(k), cfg_scale=1, timestep_shift=3.0, image_size=saiz(k), num_steps=langkah, seed=benih(k))
        yield k, Image.fromarray(((y[0].float() * 0.5 + 0.5).clamp(0, 1) * 255).round().byte().permute(1, 2, 0).numpy())
