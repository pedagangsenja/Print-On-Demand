"""Jana imej dengan HiDream-O1-Image-Dev-2604 (MIT, 8.8B), CPU sahaja (mesin 16 GB).

Kod rasmi hanya berjalan pada GPU, jadi laluan teks ke imej ditulis semula di sini daripada Space rasmi HiDream-ai/HiDream-O1-Image-Dev-2604
(sha 93114a00). Model ini tiada VAE dan tiada pengekod teks berasingan: Qwen3-VL-8B melukis piksel terus, satu token = 32x32 piksel.
- Token teks hanya melihat teks sebelumnya, jadi K/V teks dikira sekali dan dipakai semula pada semua 28 langkah.
- Pengiraan sama seperti rasmi (berat fp32 + autocast bf16): lapisan linear bf16, aliran utama, norma dan rotary fp32.
- Berat bf16 dipeta terus dari cakera; bahagian penglihatan dan lm_head tidak pernah dibaca, jadi RAM yang diperlukan ~13.9 GB.
Saiz dikunci kepada senarai rasmi; untuk poster 2:3 = 1664x2496.
"""
import math

import torch
import torch.nn.functional as F
from PIL import Image

from arahan import arahan, benih
from sensenova import Peta
from unduh import unduh

DT = torch.bfloat16
# salinan bf16 bagi berat rasmi fp32: 11 lapisan disemak sama bit demi bit dengan HiDream-ai/HiDream-O1-Image-Dev-2604 (b6acc2fe) selepas dibundarkan
BERAT = ("drbaph/HiDream-O1-Image-Dev-2604-BF16", "aa278c14956674fcddb9b78feed8905fe9a5364a", "model.safetensors")
RASMI = ("HiDream-ai/HiDream-O1-Image-Dev-2604", "b6acc2fe452b3120430620dc4354fa442ee081ea")
FOLDER = "model/hidream"
LEBAR, TINGGI, PETAK = 1664, 2496, 32
JADUAL = [999, 987, 974, 960, 945, 929, 913, 895, 877, 857, 836, 814, 790, 764, 737, 707, 675, 640, 602, 560, 515, 464, 409, 347, 278, 199, 110, 8]
HINGAR = 8.0
LAPISAN, KEPALA, KEPALA_KV, DIM = 36, 32, 8, 128
TITIK_IMEJ = 4096  # kedudukan rotary imej bermula di sini pada ketiga-tiga paksi


def norma(x, w):
    x = x.float()
    return x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + 1e-6) * w


def rotary(kedudukan):
    """kedudukan: [3, n] (masa, baris, lajur) -> cos, sin [n, 1, 128]; frekuensi masa, baris dan lajur berselang-seli (mRoPE 24, 20, 20)."""
    f = kedudukan.float()[..., None] / 5e6 ** (torch.arange(0, DIM, 2, dtype=torch.float32) / DIM)
    g = f[0].clone()
    for paksi in (1, 2):
        g[:, paksi:60:3] = f[paksi][:, paksi:60:3]
    g = torch.cat((g, g), -1)[:, None]
    return g.cos(), g.sin()


def putar(x, cos, sin):
    a, b = x.chunk(2, -1)
    return (x * cos + torch.cat((-b, a), -1) * sin).to(DT)


class HiDream:
    def __init__(self, fail):
        self.p = Peta(fail)
        nama = [k.rsplit(".weight")[0] for k in self.p.isi if k.startswith("model.language_model.layers.0.")]
        potong = len("model.language_model.layers.0.")
        self.w = [{n[potong:]: self.p[f"model.language_model.layers.{i}.{n[potong:]}.weight"] for n in nama} for i in range(LAPISAN)]
        self.norma_akhir = self.p["model.language_model.norm.weight"]

    def lapisan(self, i, x, cos, sin, kv=None):
        w, n = self.w[i], x.shape[0]
        h = norma(x, w["input_layernorm"]).to(DT)
        q = putar(norma(F.linear(h, w["self_attn.q_proj"]).view(n, KEPALA, DIM), w["self_attn.q_norm"]), cos, sin)
        k = putar(norma(F.linear(h, w["self_attn.k_proj"]).view(n, KEPALA_KV, DIM), w["self_attn.k_norm"]), cos, sin)
        v = F.linear(h, w["self_attn.v_proj"]).view(n, KEPALA_KV, DIM)
        simpan = (k, v)
        if kv:
            k, v = torch.cat((kv[0], k)), torch.cat((kv[1], v))
        q, k, v = q.transpose(0, 1)[None], *(a.transpose(0, 1).repeat_interleave(KEPALA // KEPALA_KV, 0)[None] for a in (k, v))
        h = F.scaled_dot_product_attention(q, k, v, is_causal=kv is None)[0].transpose(0, 1).reshape(n, -1)
        x = x + F.linear(h, w["self_attn.o_proj"])
        h = norma(x, w["post_attention_layernorm"]).to(DT)
        h = F.silu(F.linear(h, w["mlp.gate_proj"])) * F.linear(h, w["mlp.up_proj"])
        return x + F.linear(h, w["mlp.down_proj"]), simpan

    def baca(self, token):
        """token teks tanpa token masa -> K/V setiap lapisan."""
        x = self.p["model.language_model.embed_tokens.weight"][token].float()
        cos, sin = rotary(torch.arange(len(token)).expand(3, -1))
        kv = []
        for i in range(LAPISAN):
            x, s = self.lapisan(i, x, cos, sin)
            kv.append(s)
        return kv

    def ramal(self, z, langkah, kv, cos, sin):
        """z: [petak, 3072] -> ramalan gambar bersih."""
        t = 1000.0 - langkah
        f = t * torch.exp(-math.log(10000) * torch.arange(128, dtype=torch.float32) / 128)
        p = self.p
        masa = F.linear(torch.cat((f.cos(), f.sin()))[None].to(DT), p["model.t_embedder1.mlp.0.weight"], p["model.t_embedder1.mlp.0.bias"])
        masa = F.linear(F.silu(masa), p["model.t_embedder1.mlp.2.weight"], p["model.t_embedder1.mlp.2.bias"])
        x = F.linear(F.linear(z.to(DT), p["model.x_embedder.proj1.weight"]), p["model.x_embedder.proj2.weight"], p["model.x_embedder.proj2.bias"])
        x = torch.cat((masa, x)).float()
        for i in range(LAPISAN):
            x, _ = self.lapisan(i, x, cos, sin, kv[i])
        x = norma(x[1:], self.norma_akhir).to(DT)
        return F.linear(x, p["model.final_layer2.linear.weight"], p["model.final_layer2.linear.bias"]).float()


def hidream(kerja):
    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer

    from jana import catat
    fail = unduh(*BERAT, FOLDER)
    tok = AutoTokenizer.from_pretrained(snapshot_download(RASMI[0], revision=RASMI[1], local_dir=FOLDER + "/token", allow_patterns=["tokenizer*", "vocab.json", "merges.txt", "*.jinja", "chat_template.json", "added_tokens.json", "special_tokens_map.json"]))
    m = HiDream(fail)
    catat("model dibuka")
    baris, lajur = TINGGI // PETAK, LEBAR // PETAK
    for k in kerja:
        teks = f"<|im_start|>user\n{arahan(k)}<|im_end|>\n<|im_start|>assistant\n<|boi_token|><|tms_token|>"
        token = tok.encode(teks, add_special_tokens=False)
        assert token[-1] == 151673, token[-4:]  # token masa: diganti dengan langkah semasa
        n = len(token)
        kv = m.baca(torch.tensor(token[:-1]))
        r, c = torch.meshgrid(torch.arange(baris), torch.arange(lajur), indexing="ij")
        petak = torch.stack((torch.zeros_like(r), r, c)).flatten(1) + TITIK_IMEJ
        cos, sin = rotary(torch.cat((torch.full((3, 1), n - 1), petak), 1))
        z = HINGAR * torch.randn((3, TINGGI, LEBAR), generator=torch.Generator().manual_seed(benih(k) + 1))
        z = z.view(3, baris, PETAK, lajur, PETAK).permute(1, 3, 0, 2, 4).reshape(baris * lajur, -1)
        g = torch.Generator().manual_seed(benih(k) + 2)
        for i, langkah in enumerate(JADUAL):
            x0 = m.ramal(z, langkah, kv, cos, sin)
            s = (JADUAL + [0])[i + 1] / 1000
            z = s * HINGAR * torch.randn(x0.shape, generator=g) + (1 - s) * x0
            catat(k, "langkah", i + 1, "/", len(JADUAL))
        x = z.view(baris, lajur, 3, PETAK, PETAK).permute(2, 0, 3, 1, 4).reshape(3, TINGGI, LEBAR)
        yield k, Image.fromarray(((x + 1) / 2 * 255).round().clamp(0, 255).byte().permute(1, 2, 0).numpy())
