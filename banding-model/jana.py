"""Jana satu poster lettering dengan satu model, CPU sahaja (mesin 16 GB).

guna: python jana.py <model> <kod>    -> out/<model>_<kod>.png
Semua model di sini berlesen Apache 2.0 atau MIT (boleh guna untuk komersial). Lesen disemak 25 Dis 2026.
Versi model dikunci (REV) supaya hasil boleh diulang.
"""
import gc
import os
import shutil
import sys
import time

import torch
import torch.nn.functional as F
from huggingface_hub import snapshot_download
from safetensors import safe_open
from safetensors.torch import load_file

from arahan import arahan

LEBAR, TINGGI, BENIH = 768, 1152, 42
DT = torch.bfloat16
REV = {
    "Tongyi-MAI/Z-Image-Turbo": "f332072aa78be7aecdf3ee76d5c247082da564a6",
    "Qwen/Qwen-Image-2512": "25468b98e3276ca6700de15c6628e51b7de54a26",
    "lightx2v/Qwen-Image-2512-Lightning": "4609161e308ce82018a42c2a0c9b107e865bb751",
    "black-forest-labs/FLUX.2-klein-4B": "e7b7dc27f91deacad38e78976d1f2b499d76a294",
    "OpenMOSS-Team/MOSS-Image-SFT": "f972bd4b4b9e3852133cc5da954d87bc32cd8fb9",
    "lodestones/MOSS-Image-SFT-8-steps-dmd": "f95df83b5e90ae91ea412434b3f9b7f1c8c6314f",
}
MULA = time.time()


def catat(*a):
    print(round(time.time() - MULA), "s |", *a, flush=True)


def ambil(repo, *corak):
    d = snapshot_download(repo, revision=REV[repo], local_dir="model/" + repo.split("/")[1], allow_patterns=list(corak))
    catat("dimuat turun", repo, corak)
    return d


def benih():
    return torch.Generator("cpu").manual_seed(BENIH)


def pasang_lora(model, fail, awalan="", kuat=1.0):
    """LoRA tidak dicantum ke dalam pemberat: perubahan kecil hilang jika dibundarkan ke bf16 / fp8."""
    s = load_file(fail)
    nama = [k[len(awalan):-len(".lora_down.weight")] for k in s if k.endswith(".lora_down.weight")]
    for n in nama:
        d, u, a = (s[f"{awalan}{n}.{x}"] for x in ("lora_down.weight", "lora_up.weight", "alpha"))
        skala = float(a) / d.shape[0] * kuat
        model.get_submodule(n).register_forward_hook(lambda m, x, y, d=d.to(DT), u=u.to(DT), skala=skala: y + F.linear(F.linear(x[0], d), u) * skala)
    catat("LoRA", len(nama), "lapisan, kekuatan", kuat)


def zimage(teks):
    from diffusers import ZImagePipeline
    d = ambil("Tongyi-MAI/Z-Image-Turbo", "*.json", "scheduler/*", "tokenizer/*", "text_encoder/*", "transformer/*", "vae/*")
    p = ZImagePipeline.from_pretrained(d, transformer=None, vae=None, torch_dtype=DT)
    emb = p.encode_prompt(teks, device="cpu", do_classifier_free_guidance=False)[0]
    del p
    gc.collect()
    catat("arahan dibaca")
    p = ZImagePipeline.from_pretrained(d, text_encoder=None, tokenizer=None, torch_dtype=DT)
    p.vae.to(torch.float32)
    return p(prompt_embeds=emb, height=TINGGI, width=LEBAR, num_inference_steps=9, guidance_scale=0.0, generator=benih()).images[0]


def flux2(teks):
    from diffusers import Flux2KleinPipeline
    d = ambil("black-forest-labs/FLUX.2-klein-4B", "*.json", "scheduler/*", "tokenizer/*", "text_encoder/*", "transformer/*", "vae/*")
    p = Flux2KleinPipeline.from_pretrained(d, transformer=None, vae=None, torch_dtype=DT)
    emb = p.encode_prompt(teks, device="cpu")[0]
    del p
    gc.collect()
    catat("arahan dibaca")
    p = Flux2KleinPipeline.from_pretrained(d, text_encoder=None, tokenizer=None, torch_dtype=DT)
    return p(prompt_embeds=emb, height=TINGGI, width=LEBAR, num_inference_steps=4, guidance_scale=1.0, generator=benih()).images[0]


def moss(teks):
    from transformers import AutoModel, AutoTokenizer
    a = "OpenMOSS-Team/MOSS-Image-SFT"
    d = ambil(a, "*.json", "*.py", "scheduler/*", "tokenizer/*", "text_encoder/*", "vae/*")
    sys.path.insert(0, d)
    from pipeline_moss_image import MOSSImagePipeline, MOSSImageScheduler, MOSSImageTransformer
    from diffusers import AutoencoderKLFlux2
    tok = AutoTokenizer.from_pretrained(d + "/tokenizer")
    te = AutoModel.from_pretrained(d + "/text_encoder", dtype=DT, device_map="auto", max_memory={"cpu": "9GiB"}, offload_folder="sementara").eval()
    f = tok.apply_chat_template([{"role": "user", "content": teks}], tokenize=False, add_generation_prompt=True, enable_thinking=True)
    emb = te(**tok(f, return_tensors="pt"), use_cache=False, return_dict=True).last_hidden_state.to("cpu").clone()
    del te
    gc.collect()
    shutil.rmtree(d + "/text_encoder")
    catat("arahan dibaca", tuple(emb.shape))
    ambil(a, "transformer/*")
    tr = MOSSImageTransformer.from_pretrained(d + "/transformer", torch_dtype=DT).eval()
    pasang_lora(tr, ambil("lodestones/MOSS-Image-SFT-8-steps-dmd", "lora_latest.safetensors") + "/lora_latest.safetensors", "diffusion_model.", 0.7)
    p = MOSSImagePipeline(transformer=tr, scheduler=MOSSImageScheduler.from_pretrained(d + "/scheduler"), text_encoder=None, tokenizer=None,
                          vae=AutoencoderKLFlux2.from_pretrained(d + "/vae", torch_dtype=torch.float32))
    return p(prompt_embeds=emb, height=TINGGI, width=LEBAR, num_inference_steps=8, guidance_scale=1.0, generator=benih()).images[0]


class AlirBlok:
    """Pemberat fp8 20 GB tidak muat dalam RAM: setiap blok dimuat sebelum dikira dan dilepaskan selepasnya."""

    def __init__(self, model, fail, simpan=22):
        self.f = safe_open(fail, framework="pt")
        self.kunci = {}
        for k in self.f.keys():
            t = k.split(".")
            self.kunci.setdefault(int(t[1]) if t[0] == "transformer_blocks" else -1, []).append(k)
        self.ram = {i: self.baca(i) for i in range(simpan)}
        model.load_state_dict(self.buka(-1), assign=True, strict=False)
        for i, b in enumerate(model.transformer_blocks):
            b.register_forward_pre_hook(lambda m, x, i=i: m.load_state_dict(self.buka(i), assign=True, strict=True) and None)
            b.register_forward_hook(lambda m, x, y: m.to("meta") and None)

    def baca(self, i):
        return {k: self.f.get_tensor(k).clone() for k in self.kunci[i]}

    def buka(self, i):
        w = self.ram.get(i) or self.baca(i)
        potong = len(f"transformer_blocks.{i}.") if i >= 0 else 0
        o = {}
        for k, v in w.items():
            if k.endswith(".weight_scale"):
                continue
            if v.dtype == torch.float8_e4m3fn:
                v = v.to(torch.float32).mul_(w[k + "_scale"].to(torch.float32))
            o[k[potong:]] = v.to(DT)
        return o


def qwen(teks):
    import math

    from diffusers import FlowMatchEulerDiscreteScheduler, QwenImagePipeline, QwenImageTransformer2DModel
    from diffusers.models.transformers.transformer_qwenimage import QwenEmbedRope
    from transformers import Qwen2_5_VLForConditionalGeneration
    a = "Qwen/Qwen-Image-2512"
    d = ambil(a, "*.json", "scheduler/*", "tokenizer/*", "text_encoder/*", "vae/*", "transformer/config.json")
    te = Qwen2_5_VLForConditionalGeneration.from_pretrained(d + "/text_encoder", dtype=DT, device_map="auto", max_memory={"cpu": "9GiB"}, offload_folder="sementara").eval()
    p = QwenImagePipeline.from_pretrained(d, transformer=None, vae=None, text_encoder=te, torch_dtype=DT)
    emb, topeng = p.encode_prompt(teks, device="cpu")
    emb = emb.to("cpu", DT).clone()
    del p, te
    gc.collect()
    shutil.rmtree(d + "/text_encoder")
    catat("arahan dibaca", tuple(emb.shape))
    n = "lightx2v/Qwen-Image-2512-Lightning"
    berat, lora = "qwen_image_2512_fp8_e4m3fn_scaled.safetensors", "Qwen-Image-2512-Lightning-4steps-V1.0-bf16.safetensors"
    laju = ambil(n, berat, lora)
    with torch.device("meta"):
        tr = QwenImageTransformer2DModel.from_config(QwenImageTransformer2DModel.load_config(d + "/transformer")).to(DT)
    tr.pos_embed = QwenEmbedRope(theta=10000, axes_dim=list(tr.config.axes_dims_rope), scale_rope=True)
    alir = AlirBlok(tr, f"{laju}/{berat}")
    pasang_lora(tr, f"{laju}/{lora}")
    # jadual asal Qwen-Image-Lightning: anjakan tetap 3
    jadual = FlowMatchEulerDiscreteScheduler.from_config({
        "base_image_seq_len": 256, "base_shift": math.log(3), "invert_sigmas": False, "max_image_seq_len": 8192, "max_shift": math.log(3),
        "num_train_timesteps": 1000, "shift": 1.0, "shift_terminal": None, "stochastic_sampling": False, "time_shift_type": "exponential",
        "use_beta_sigmas": False, "use_dynamic_shifting": True, "use_exponential_sigmas": False, "use_karras_sigmas": False})
    p = QwenImagePipeline.from_pretrained(d, transformer=tr, text_encoder=None, tokenizer=None, scheduler=jadual, torch_dtype=DT)
    p.vae.to(torch.float32)
    p.vae.enable_tiling()

    def tamat(pipe, i, t, kw):
        catat("langkah", i + 1)
        if i == 3:
            alir.ram.clear()  # beri ruang kepada VAE
        return kw
    lat = p(prompt_embeds=emb, prompt_embeds_mask=topeng, height=TINGGI, width=LEBAR, num_inference_steps=4, true_cfg_scale=1.0,
            generator=benih(), callback_on_step_end=tamat, output_type="latent").images
    lat = p._unpack_latents(lat, TINGGI, LEBAR, p.vae_scale_factor).to(torch.float32)
    c = p.vae.config
    purata, sisihan = (torch.tensor(x).view(1, c.z_dim, 1, 1, 1) for x in (c.latents_mean, c.latents_std))
    return p.image_processor.postprocess(p.vae.decode(lat * sisihan + purata, return_dict=False)[0][:, :, 0])[0]


MODEL = {"z-image": zimage, "flux2-klein": flux2, "moss-image": moss, "qwen-image": qwen}

if __name__ == "__main__":
    torch.set_num_threads(os.cpu_count())
    os.makedirs("out", exist_ok=True)
    with torch.inference_mode():
        im = MODEL[sys.argv[1]](arahan(sys.argv[2]))
    im.convert("RGB").save(f"out/{sys.argv[1]}_{sys.argv[2]}.png")
    catat("SIAP", sys.argv[1], sys.argv[2], im.size)
