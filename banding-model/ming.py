"""Jana lettering dengan Ming-Image-0.2-Design (MIT), CPU sahaja (mesin 16 GB).

guna: python ming.py teks <kod,kod,...>   -> emb_ming.pt   (pengekod teks 34 GB, dimuat turun dan dikira lapisan demi lapisan)
      python ming.py imej <kod,kod,...>   -> out/ming-image_<kod>.png
Kod model datang dari Space komuniti hugging-apps/ming-image-0-2-design, dikunci pada versi yang sudah dibaca.
"""
import gc
import json
import os
import sys

import torch
import torch.nn as nn
import torch.nn.functional as F
from huggingface_hub import hf_hub_download, snapshot_download
from safetensors import safe_open

from arahan import arahan
from hantar import hantar
from jana import DT, catat, ukuran

REPO, REV = "inclusionAI/Ming-Image-0.2-Design", "0d203f806e99f4979d26ea3d19f60a7bd4f2292b"
KOD, KOD_REV = "hugging-apps/ming-image-0-2-design", "6b683646f5a7e1b5e33c3907cf2d69a9cd8ae0da"
M = "model/ming/"


def ambil(*corak):
    snapshot_download(REPO, revision=REV, local_dir=M, allow_patterns=list(corak))
    catat("dimuat turun", corak)


class Tangkap(Exception):
    pass


class Penangkap(nn.Module):
    """Ganti lapisan pertama: simpan input lapisan yang disediakan oleh model."""

    def forward(self, h, **k):
        self.h, self.k = h, k
        raise Tangkap


def teks(kerja):
    from transformers import AutoModelForCausalLM, PreTrainedTokenizerFast
    from ming_kod.ming.configuration_bailing_moe_v2 import BailingMoeV2Config
    from ming_kod.ming.modeling_bailing_moe_v2 import BailingMoeV2ForCausalLM, BailingMoeV2RotaryEmbedding3D
    from ming_kod.ming.pipeline import ASSISTANT_PREFIX, EOS, SYSTEM_PROMPT, USER_PREFIX
    ambil("mllm/*.json", "mlp/*", "connector/*")
    peta = json.load(open(M + "mllm/model.safetensors.index.json"))["weight_map"]

    def berat(kunci):
        o = {}
        for s in sorted({peta[k] for k in kunci}):
            hf_hub_download(REPO, "mllm/" + s, revision=REV, local_dir=M)
            with safe_open(M + "mllm/" + s, framework="pt") as f:
                o.update({k: f.get_tensor(k).to(DT).clone() for k in kunci if peta[k] == s})
        return o

    c = dict(json.load(open(M + "mllm/config.json"))["llm_config"], _attn_implementation="eager")
    cfg = BailingMoeV2Config(**c)
    with torch.device("meta"):
        m = BailingMoeV2ForCausalLM(cfg).to(DT).model.eval()
    m.rotary_emb = BailingMoeV2RotaryEmbedding3D(config=cfg)
    asas = berat(["model.model.word_embeddings.weight", "model.model.norm.weight"])
    m.word_embeddings.weight = nn.Parameter(asas["model.model.word_embeddings.weight"], requires_grad=False)
    m.norm.weight = nn.Parameter(asas["model.model.norm.weight"], requires_grad=False)
    tok = PreTrainedTokenizerFast.from_pretrained(M + "mllm")
    c2 = json.load(open(M + "mlp/config.json"))
    with safe_open(M + "mlp/model.safetensors", framework="pt") as f:
        sd = {k: f.get_tensor(k) for k in f.keys()}
    n = 256
    lapisan, keadaan = m.layers, {}
    for kod in kerja:
        ids = tok(SYSTEM_PROMPT + EOS + USER_PREFIX + arahan(kod) + EOS + ASSISTANT_PREFIX + "<image>" + "<imagePatch>" * n + "</image>", return_tensors="pt")["input_ids"]
        assert ids[0, -(n + 2):].tolist() == [cfg.image_start_token] + [cfg.image_patch_token] * n + [cfg.image_end_token]
        emb = m.word_embeddings(ids).clone()
        emb[0, -(n + 1):-1] = sd["query_tokens_dict.16x16"].to(DT)
        p = Penangkap()
        m.layers = nn.ModuleList([p])
        try:
            m(input_ids=ids, attention_mask=torch.ones_like(ids), inputs_embeds=emb, use_cache=False, image_mask=ids == cfg.image_patch_token, output_hidden_states=True)
        except Tangkap:
            pass
        keadaan[kod] = (p.k, [p.h])
    for i, l in enumerate(lapisan):
        awal = f"model.model.layers.{i}."
        l.load_state_dict({k[len(awal):]: v for k, v in berat([k for k in peta if k.startswith(awal)]).items()}, assign=True, strict=True)
        for k, semua in keadaan.values():
            semua.append(l(semua[-1], **k)[0])
            assert torch.isfinite(semua[-1]).all()
        l.to("meta")
        gc.collect()
        baki = {peta[k] for j in range(i + 1, len(lapisan)) for k in peta if k.startswith(f"model.model.layers.{j}.")}
        for s in set(peta.values()) - baki:
            if os.path.exists(M + "mllm/" + s):
                os.remove(M + "mllm/" + s)
        catat("lapisan", i)
    con = AutoModelForCausalLM.from_pretrained(M + "connector", dtype=DT).eval()
    for l in con.model.layers:
        l.self_attn.is_causal = False
    ch = con.config.hidden_size
    masuk, keluar = nn.Linear(2048, ch, dtype=DT), nn.Linear(ch, 2560, dtype=DT)
    terus = nn.Sequential(nn.RMSNorm(2048 * 3, eps=1e-5, dtype=DT), nn.Linear(2048 * 3, 3840, dtype=DT))
    masuk.load_state_dict({"weight": sd["proj_in.weight"], "bias": sd["proj_in.bias"]})
    keluar.load_state_dict({"weight": sd["proj_out.weight"], "bias": sd["proj_out.bias"]})
    terus.load_state_dict({"0.weight": sd["proj_directvlm.0.weight"], "1.weight": sd["proj_directvlm.1.weight"], "1.bias": sd["proj_directvlm.1.bias"]})
    hasil = {}
    for kod, (_, semua) in keadaan.items():
        semua[-1] = m.norm(semua[-1])
        x = con.model(inputs_embeds=masuk(semua[-1][:, -(n + 1):-1]), attention_mask={"full_attention": torch.zeros((1, 1, n, n), dtype=DT)}, output_hidden_states=True).hidden_states[-1]
        x = keluar(x)
        if c2["connector_norm"]:
            x = F.normalize(x, dim=-1)
        if c2["text_encoder_norm"]:
            x = x * 1000.0
        d = terus(torch.cat([semua[j][:, :-(n + 2)] for j in c2["selected_hidden_states_layers"]], -1))
        hasil[kod] = (x[0].clone(), d[0].clone())
    torch.save(hasil, "emb_ming.pt")
    catat("arahan dibaca")


def imej(kerja):
    from PIL import Image
    from diffusers import FlowMatchEulerDiscreteScheduler
    from diffusers.models.autoencoders import AutoencoderKLQwenImage
    from ming_kod.ming import pipeline as pl
    from ming_kod.ming.transformer_z_image import ZImageTransformer2DModel
    ambil("transformer/*", "vae/*", "scheduler/*")
    tr = ZImageTransformer2DModel.from_pretrained(M + "transformer", dtype=DT)
    pl._materialize_meta_tensors(tr)
    tr.x_pad_token.zero_()
    tr.cap_pad_token.zero_()
    vae = AutoencoderKLQwenImage.from_pretrained(M + "vae", dtype=torch.float32)
    pl._materialize_meta_tensors(vae)
    jadual = FlowMatchEulerDiscreteScheduler.from_pretrained(M + "scheduler")
    jadual.register_to_config(use_dynamic_shifting=True)

    class Paip(pl.MingImagePipeline):
        def __init__(s):
            s.transformer, s.vae, s.scheduler, s.device = tr.eval(), vae.eval(), jadual, "cpu"

        def encode_prompt(s, k):
            return emb[k]

    emb = torch.load("emb_ming.pt")
    for kod in kerja:
        im = pl.decode_to_pil(Paip()(kod, num_inference_steps=12, callback=lambda i, n: catat("langkah", i, n), **ukuran(kod)))
        asas = im.convert("RGBA")  # model ini boleh memberi latar lutsinar; rata atas hitam
        fail = f"out/ming-image_{kod}.png"
        Image.alpha_composite(Image.new("RGBA", asas.size, (0, 0, 0, 255)), asas).convert("RGB").save(fail)
        catat("SIAP ming-image", kod, im.size, im.mode)
        if "GITHUB_TOKEN" in os.environ:
            hantar(fail)


if __name__ == "__main__":
    torch.set_num_threads(os.cpu_count())
    os.makedirs("out", exist_ok=True)
    if not os.path.exists("ming_kod/ming"):
        snapshot_download(KOD, repo_type="space", revision=KOD_REV, local_dir="ming_kod", allow_patterns=["ming/*.py"])
    with torch.no_grad():
        {"teks": teks, "imej": imej}[sys.argv[1]](sys.argv[2].split(","))
