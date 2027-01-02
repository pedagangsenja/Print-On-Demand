"""Jana lettering dengan satu model, CPU sahaja (mesin 16 GB). Model dimuat sekali, kemudian semua ayat dijana berturut-turut.

guna: python jana.py <model> <kod,kod,...>    -> out/<model>_<kod>.png (terus dihantar jika dalam GitHub Actions)
Semua model di sini berlesen Apache 2.0 atau MIT, kecuali FLUX 3 Image Klein: FLUX Kommunity License, output boleh dijual
selagi hasil setahun < US$5 juta dan setiap output disemak dahulu. Lesen disemak 25 Dis 2026.
Versi model dikunci (REV) supaya hasil boleh diulang.
"""
import gc
import os
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from functools import partial

import torch
import torch.nn.functional as F
from huggingface_hub import snapshot_download
from safetensors import safe_open
from safetensors.torch import load_file

from arahan import COMEL, TEGAK, arahan, benih, gaya, saiz
from flux import POSTER, berwarna, cetakan, kapsyen, lukis_semula, panjang, pendek, pratonton, sunting
from hantar import hantar
from hidream import hidream
from sensenova import sensenova
from tukar import AYAT_TUKAR, tukar
from unduh import unduh

DT = torch.bfloat16
REV = {
    "kandinskylab/Kandinsky-ImageSR-2.0-Flash": "18fa6a87",  # MIT
    "Tongyi-MAI/Z-Image-Turbo": "f332072aa78be7aecdf3ee76d5c247082da564a6",
    "Qwen/Qwen-Image-2512": "25468b98e3276ca6700de15c6628e51b7de54a26",
    "lightx2v/Qwen-Image-2512-Lightning": "4609161e308ce82018a42c2a0c9b107e865bb751",
    "black-forest-labs/FLUX.2-klein-4B": "e7b7dc27f91deacad38e78976d1f2b499d76a294",
    "unsloth/flux-3-image-klein": "67662613c10c92a1364cb3da8c6f7447977c7ce9",  # salinan bait demi bait daripada black-forest-labs
    "OpenMOSS-Team/MOSS-Image-SFT": "f972bd4b4b9e3852133cc5da954d87bc32cd8fb9",
    "Wuli-art/Qwen-Image-2512-Turbo-LoRA-2-Steps": "85afdc701a730b8866d9aa7c7a2eb5bf019b8c00",
    "lodestones/MOSS-Image-SFT-8-steps-dmd": "f95df83b5e90ae91ea412434b3f9b7f1c8c6314f",
    "akhaliq/MOSS-Image-SFT-4-steps": "2ded95c37a029360245926fe72e475e30039bbfb",
    "lodestones/Kromoss": "6aa0ae3503a073dc1b23d506a188972cc3cb8972",
    "ChenDY/NitroFusion2": "31614c6fc9ef01ebb74d5ca99b830b277d876b02",
    "byliutao/Longcat-Image-Turbo": "9e24b978544d2c7f7223ab3bfda718dc8db69c80",
    "ATH-MaaS/Ovis-Image-7B": "41be1c5821a92c970d63d7eb595a2fd3fe32b22e",
}
DERMA = ("Create new artwork, using the first image only as the lettering-style donor: take its stroke construction, slant and line stacking, "
         "but none of its words. ")
DERMA_PECAH = ("The first image is a contact sheet of brush-stroke samples by one lettering artist. Use it only to learn the pen, stroke weight, slant, "
               "stroke ends and curls. Do not reproduce its grid, its panels, its letters or its words. ")
RUJUK = int(os.environ.get("RUJUK", 576))  # sisi panjang gambar rujukan; lebih kecil = lebih laju
LANGKAH = (4, 6, 8, 16)
FLUX3 = [f"{b}-0000{i}-of-00002.safetensors" for b in ("text_encoder/model", "transformer/diffusion_pytorch_model") for i in (1, 2)]
MULA = time.time()


def catat(*a):
    print(round(time.time() - MULA), "s |", *a, flush=True)


def ambil(repo, *corak):
    d = snapshot_download(repo, revision=REV[repo], local_dir="model/" + repo.split("/")[1], allow_patterns=list(corak))
    catat("dimuat turun", repo, corak)
    return d


def ukuran(kod):
    lebar, tinggi = saiz(kod)
    return {"width": lebar, "height": tinggi, "generator": torch.Generator("cpu").manual_seed(benih(kod))}


def pasang_lora(model, fail, awalan="", kuat=1.0, turun="lora_down", naik="lora_up"):
    """LoRA tidak dicantum ke dalam pemberat: perubahan kecil hilang jika dibundarkan ke bf16 / fp8."""
    s, pegangan = load_file(fail), []
    nama = [k[len(awalan):-len(f".{turun}.weight")] for k in s if k.endswith(f".{turun}.weight")]
    for n in nama:
        d, u = s[f"{awalan}{n}.{turun}.weight"], s[f"{awalan}{n}.{naik}.weight"]
        skala = float(s.get(f"{awalan}{n}.alpha", d.shape[0])) / d.shape[0] * kuat
        pegangan.append(model.get_submodule(n).register_forward_hook(lambda m, x, y, d=d.to(DT), u=u.to(DT), skala=skala: y + F.linear(F.linear(x[0], d), u) * skala))
    catat("LoRA", len(nama), "lapisan, kekuatan", kuat)
    return pegangan


def zimage(kerja, nitro=False):
    """nitro: NitroFusion2, Z-Image-Turbo disuling semula kepada 2 langkah; LoRA pembuatnya dipasang pada langkah pertama sahaja."""
    from diffusers import FlowMatchEulerDiscreteScheduler, ZImagePipeline, ZImageTransformer2DModel
    d = ambil("Tongyi-MAI/Z-Image-Turbo", "*.json", "scheduler/*", "tokenizer/*", "text_encoder/*", "vae/*", *([] if nitro else ["transformer/*"]))
    p = ZImagePipeline.from_pretrained(d, transformer=None, vae=None, torch_dtype=DT)
    emb = {k: p.encode_prompt(arahan(k), device="cpu", do_classifier_free_guidance=False)[0] for k in kerja}
    del p
    gc.collect()
    catat("arahan dibaca")
    if nitro:
        n, lora = "ChenDY/NitroFusion2", "nf2-dedistill-lora.safetensors"
        n = ambil(n, "transformer/*", lora)
        tr = ZImageTransformer2DModel.from_pretrained(n, subfolder="transformer", torch_dtype=DT)
        p = ZImagePipeline.from_pretrained(d, text_encoder=None, tokenizer=None, transformer=tr, torch_dtype=DT)
        p.scheduler = FlowMatchEulerDiscreteScheduler.from_config(p.scheduler.config, shift=6.0)
    else:
        p = ZImagePipeline.from_pretrained(d, text_encoder=None, tokenizer=None, torch_dtype=DT)
    p.vae.to(torch.float32)
    for k in kerja:
        kw = {"num_inference_steps": 9}
        if nitro:
            pegangan = pasang_lora(tr, f"{n}/{lora}", "transformer.", 0.5, turun="lora_A", naik="lora_B")

            def lepas(p, i, t, isi):
                for h in pegangan:
                    h.remove()
                return isi
            kw = {"num_inference_steps": 2, "sigmas": [1.0, 0.5], "callback_on_step_end": lepas}
        yield k, p(prompt_embeds=emb[k], guidance_scale=0.0, **kw, **ukuran(k)).images[0]


def flux2(kerja):
    from diffusers import Flux2KleinPipeline
    d = ambil("black-forest-labs/FLUX.2-klein-4B", "*.json", "scheduler/*", "tokenizer/*", "text_encoder/*", "transformer/*", "vae/*")
    p = Flux2KleinPipeline.from_pretrained(d, transformer=None, vae=None, torch_dtype=DT)
    emb = {k: p.encode_prompt(arahan(k), device="cpu")[0] for k in kerja}
    del p
    gc.collect()
    catat("arahan dibaca")
    p = Flux2KleinPipeline.from_pretrained(d, text_encoder=None, tokenizer=None, torch_dtype=DT)
    for k in kerja:
        yield k, p(prompt_embeds=emb[k], num_inference_steps=4, guidance_scale=1.0, **ukuran(k)).images[0]


def resipi(k):
    """Pilihan setiap gaya selepas ujian 25 Dis. Berus kasar cukup 4 langkah. Reben, ikal dan logo berat 8 langkah TANPA rujukan: dengan rujukan, perkataan
    gambar rujukan terikut masuk ("Tunshine", "Fratitude"). Gaya lain 8 langkah + rujukan."""
    g = gaya(k)
    if g in ("berus-kering", "potong-tebal", "marker-bersudut"):
        return 4, False, kapsyen
    if g in COMEL or g in ("papan-tanda", "ikal-padat", "logo-berat"):  # kapsyen memberi huruf rata; arahan melukis garis halus di dalam huruf
        return 8, False, kapsyen
    return 8, True, arahan


def flux3(kerja, langkah=16, rujuk=False, tulis=arahan, pilih=None):
    """rujuk: gambar rujukan gaya = design kita sendiri dalam rujukan/<gaya>.png (bukan karya pereka lain); "pecah" = rujukan dipotong 6 petak dan
    disusun rawak, supaya model belajar bentuk strok tetapi tidak menyalin perkataannya. pilih(k) menentukan ketiga-tiganya bagi setiap ayat."""
    pilih = pilih or (lambda k: (langkah, rujuk, tulis))
    from diffusers import ModularPipeline
    from PIL import Image
    r = "unsloth/flux-3-image-klein"
    d = ambil(r, "*.json", "*.txt", "vae/*")
    for f in FLUX3:
        unduh(r, REV[r], f, d)
    with open(d + "/modular_model_index.json", encoding="utf-8") as f:
        indeks = f.read()
    with open(d + "/modular_model_index.json", "w", encoding="utf-8") as f:
        f.write(indeks.replace("black-forest-labs/flux-3-image-klein", os.path.abspath(d)))
    blok = ModularPipeline.from_pretrained(d).blocks
    blok.sub_blocks.pop("prompt_upsampler")
    teks = blok.sub_blocks.pop("text_encoder")
    te = teks.init_pipeline(d)
    te.load_components(dtype={"default": DT})
    emb = {}
    for k in kerja:
        _, rujuk, tulis = pilih(k)
        awal = "" if not rujuk or tulis is not arahan else DERMA_PECAH if rujuk == "pecah" else DERMA
        st = te(prompt=awal + tulis(k))
        emb[k] = {o.name: st.get(o.name) for o in teks.intermediate_outputs if st.get(o.name) is not None}
    del te
    gc.collect()
    catat("arahan dibaca", len(kerja))
    p = blok.init_pipeline(d)
    p.load_components(dtype={"vae": torch.float32, "default": DT})
    for k in kerja:
        langkah, rujuk, tulis = pilih(k)
        if rujuk == "tukar":  # poster asal penuh, saiz hasil = saiz poster asal
            im = Image.open(f"rujukan/tukar/{AYAT_TUKAR[k.split('@')[0]][0]}.png").convert("RGB")
            yield k, p(**emb[k], image=im, width=im.width, height=im.height, num_inference_steps=langkah, output="images",
                       generator=torch.Generator().manual_seed(benih(k)))[0]
            continue
        kw = ukuran(k)
        if tulis in POSTER:
            kw["width"], kw["height"] = TEGAK
        if rujuk:
            nama = f"font/{k.split('@')[0]}" if rujuk == "font" else f"{'pecah/' if rujuk == 'pecah' else ''}{gaya(k)}"
            kw["image"] = Image.open(f"rujukan/{nama}.png").convert("RGB")
            kw["image"].thumbnail((RUJUK, RUJUK))
        yield k, p(**emb[k], num_inference_steps=langkah, output="images", **kw)[0]


def moss(kerja, langkah=8, lora=("lodestones/MOSS-Image-SFT-8-steps-dmd", "lora_latest.safetensors", 0.7), kromoss=None):
    """kromoss: nama fail pemberat Kromoss (MOSS ditala semula pada 1024 px); pengekod teks dan VAE sama dengan MOSS."""
    from transformers import AutoModel, AutoTokenizer
    a = "OpenMOSS-Team/MOSS-Image-SFT"
    d = ambil(a, "*.json", "*.py", "scheduler/*", "tokenizer/*", "text_encoder/*", "vae/*")
    sys.path.insert(0, d)
    from pipeline_moss_image import MOSSImagePipeline, MOSSImageScheduler, MOSSImageTransformer
    from diffusers import AutoencoderKLFlux2
    tok = AutoTokenizer.from_pretrained(d + "/tokenizer")
    te = AutoModel.from_pretrained(d + "/text_encoder", dtype=DT, device_map="auto", max_memory={"cpu": "9GiB"}, offload_folder="sementara").eval()
    emb = {}
    for k in kerja:
        f = tok.apply_chat_template([{"role": "user", "content": arahan(k)}], tokenize=False, add_generation_prompt=True, enable_thinking=True)
        emb[k] = te(**tok(f, return_tensors="pt"), use_cache=False, return_dict=True).last_hidden_state.to("cpu").clone()
    del te
    gc.collect()
    shutil.rmtree(d + "/text_encoder")
    catat("arahan dibaca")
    if kromoss:
        w = load_file(unduh("lodestones/Kromoss", REV["lodestones/Kromoss"], kromoss, "model/Kromoss"))
        for k in [k for k in w if k.endswith(".proj.qkv.weight")]:  # susun atur ComfyUI: q, k, v dicantum
            w.update(zip((k.replace("qkv", x) for x in "qkv"), (x.clone() for x in w.pop(k).chunk(3))))
        with torch.device("meta"):
            tr = MOSSImageTransformer()
        tr.load_state_dict(w, assign=True, strict=True)
        tr.eval()
    else:
        ambil(a, "transformer/*")
        tr = MOSSImageTransformer.from_pretrained(d + "/transformer", torch_dtype=DT).eval()
    r, fail, kuat = lora
    pasang_lora(tr, unduh(r, REV[r], fail, "model/" + r.split("/")[1]), "diffusion_model.", kuat)
    p = MOSSImagePipeline(transformer=tr, scheduler=MOSSImageScheduler.from_pretrained(d + "/scheduler"), text_encoder=None, tokenizer=None,
                          vae=AutoencoderKLFlux2.from_pretrained(d + "/vae", torch_dtype=torch.float32))
    for k in kerja:
        yield k, p(prompt_embeds=emb[k], num_inference_steps=langkah, guidance_scale=1.0, **ukuran(k)).images[0]


def longcat(kerja, langkah=4):
    """LongCat-Image disuling kepada 4 langkah (CDM). Teks dalam "..." dieja huruf demi huruf oleh pipeline; penulisan semula arahan dimatikan
    supaya setiap model menerima arahan yang sama."""
    from diffusers import LongCatImagePipeline
    from transformers import Qwen2_5_VLForConditionalGeneration
    r = "byliutao/Longcat-Image-Turbo"
    d = ambil(r, "*.json", "scheduler/*", "tokenizer/*", "text_processor/*", "text_encoder/*", "vae/*")
    te = Qwen2_5_VLForConditionalGeneration.from_pretrained(d + "/text_encoder", dtype=DT, device_map="auto", max_memory={"cpu": "9GiB"}, offload_folder="sementara").eval()
    p = LongCatImagePipeline.from_pretrained(d, transformer=None, vae=None, text_encoder=te, torch_dtype=DT)
    emb = {}
    for k in kerja:
        e, kedudukan = p.encode_prompt(arahan(k))
        emb[arahan(k)] = (e.to("cpu", DT).clone(), kedudukan.to("cpu"))
    del p, te
    gc.collect()
    shutil.rmtree(d + "/text_encoder")
    catat("arahan dibaca")
    ambil(r, "transformer/*")
    p = LongCatImagePipeline.from_pretrained(d, text_encoder=None, tokenizer=None, text_processor=None, torch_dtype=DT)
    p.vae.to(torch.float32)
    p.encode_prompt = lambda prompt, **kw: emb[prompt]
    for k in kerja:
        yield k, p(arahan(k), num_inference_steps=langkah, guidance_scale=1.0, enable_prompt_rewrite=False, **ukuran(k)).images[0]


def ovis(kerja):
    from diffusers import OvisImagePipeline
    r = "ATH-MaaS/Ovis-Image-7B"
    d = ambil(r, "model_index.json", "scheduler/*", "tokenizer/*", "text_encoder/*", "vae/*")
    p = OvisImagePipeline.from_pretrained(d, transformer=None, vae=None, torch_dtype=DT)
    emb = {}
    for k in kerja:
        e, tolak, _, _ = p.encode_prompt(arahan(k), "", device="cpu")
        emb[k] = {"prompt_embeds": e.to(DT), "negative_prompt_embeds": tolak.to(DT)}
    del p
    gc.collect()
    shutil.rmtree(d + "/text_encoder")
    catat("arahan dibaca")
    ambil(r, "transformer/*")
    p = OvisImagePipeline.from_pretrained(d, text_encoder=None, tokenizer=None, torch_dtype=DT)
    p.vae.to(torch.float32)
    dekod = p.vae.decode
    p.vae.decode = lambda z, **kw: dekod(z.float(), **kw)  # latent keluar bf16, VAE fp32
    for k in kerja:
        yield k, p(**emb[k], negative_prompt=None, num_inference_steps=50, guidance_scale=5.0, **ukuran(k)).images[0]


class AlirBlok:
    """Pemberat fp8 20 GB tidak muat dalam RAM: blok seterusnya dibaca di belakang tabir semasa blok semasa dikira."""

    def __init__(self, model, fail, simpan=18):
        self.f = safe_open(fail, framework="pt")
        self.kunci = {}
        for k in self.f.keys():
            t = k.split(".")
            self.kunci.setdefault(int(t[1]) if t[0] == "transformer_blocks" else -1, []).append(k)
        self.ram = {i: self.baca(i) for i in range(simpan)}
        self.n = len(model.transformer_blocks)
        self.pekerja, self.janji = ThreadPoolExecutor(1), {}
        model.load_state_dict(self.buka(-1), assign=True, strict=False)
        for i, b in enumerate(model.transformer_blocks):
            b.register_forward_pre_hook(lambda m, x, i=i: m.load_state_dict(self.buka(i), assign=True, strict=True) and None)
            b.register_forward_hook(lambda m, x, y: m.to("meta") and None)

    def baca(self, i):
        return {k: self.f.get_tensor(k).clone() for k in self.kunci[i]}

    def buka(self, i):
        j = self.janji.pop(i, None)
        w = self.ram.get(i) or (j.result() if j else self.baca(i))
        if i >= 0:
            depan = (i + 1) % self.n
            if depan not in self.ram and depan not in self.janji:
                self.janji[depan] = self.pekerja.submit(self.baca, depan)
        potong = len(f"transformer_blocks.{i}.") if i >= 0 else 0
        o = {}
        for k, v in w.items():
            if k.endswith(".weight_scale"):
                continue
            if v.dtype == torch.float8_e4m3fn:
                v = v.to(torch.float32).mul_(w[k + "_scale"].to(torch.float32))
            o[k[potong:]] = v.to(DT)
        return o


def qwen(kerja, langkah=4):
    import math

    from diffusers import FlowMatchEulerDiscreteScheduler, QwenImagePipeline, QwenImageTransformer2DModel
    from diffusers.models.transformers.transformer_qwenimage import QwenEmbedRope
    from transformers import Qwen2_5_VLForConditionalGeneration
    a = "Qwen/Qwen-Image-2512"
    d = ambil(a, "*.json", "scheduler/*", "tokenizer/*", "text_encoder/*", "vae/*", "transformer/config.json")
    te = Qwen2_5_VLForConditionalGeneration.from_pretrained(d + "/text_encoder", dtype=DT, device_map="auto", max_memory={"cpu": "9GiB"}, offload_folder="sementara").eval()
    p = QwenImagePipeline.from_pretrained(d, transformer=None, vae=None, text_encoder=te, torch_dtype=DT)
    emb = {}
    for k in kerja:
        e, topeng = p.encode_prompt(arahan(k), device="cpu")
        emb[k] = {"prompt_embeds": e.to("cpu", DT).clone(), "prompt_embeds_mask": topeng}
    del p, te
    gc.collect()
    shutil.rmtree(d + "/text_encoder")
    catat("arahan dibaca")
    n = "lightx2v/Qwen-Image-2512-Lightning"
    berat, lora = "qwen_image_2512_fp8_e4m3fn_scaled.safetensors", "Qwen-Image-2512-Lightning-4steps-V1.0-bf16.safetensors"
    laju = ambil(n, berat, *([lora] if langkah == 4 else []))
    with torch.device("meta"):
        tr = QwenImageTransformer2DModel.from_config(QwenImageTransformer2DModel.load_config(d + "/transformer")).to(DT)
    tr.pos_embed = QwenEmbedRope(theta=10000, axes_dim=list(tr.config.axes_dims_rope), scale_rope=True)
    alir = AlirBlok(tr, f"{laju}/{berat}")
    if langkah == 4:
        pasang_lora(tr, f"{laju}/{lora}")
    else:
        w, lora = "Wuli-art/Qwen-Image-2512-Turbo-LoRA-2-Steps", "Wuli-Qwen-Image-2512-Turbo-LoRA-2steps-V1.0-bf16.safetensors"
        pasang_lora(tr, f"{ambil(w, lora)}/{lora}", "diffusion_model.", turun="lora_A", naik="lora_B")
    # jadual asal pembuat LoRA: Lightning 4 langkah = anjakan tetap 3; Wuli 2 langkah = anjakan 2.5 berakhir pada 0.7155
    anjakan, hujung = (math.log(3), None) if langkah == 4 else (math.log(2.5), 0.7155)
    jadual = FlowMatchEulerDiscreteScheduler.from_config({
        "base_image_seq_len": 256, "base_shift": anjakan, "invert_sigmas": False, "max_image_seq_len": 8192, "max_shift": anjakan,
        "num_train_timesteps": 1000, "shift": 1.0, "shift_terminal": hujung, "stochastic_sampling": False, "time_shift_type": "exponential",
        "use_beta_sigmas": False, "use_dynamic_shifting": True, "use_exponential_sigmas": False, "use_karras_sigmas": False})
    p = QwenImagePipeline.from_pretrained(d, transformer=tr, text_encoder=None, tokenizer=None, scheduler=jadual, torch_dtype=DT)
    p.vae.to(torch.float32)
    p.vae.enable_tiling()

    lat = {}
    for k in kerja:
        lat[k] = p(**emb[k], num_inference_steps=langkah, true_cfg_scale=1.0, output_type="latent", **ukuran(k)).images
        catat("kiraan siap", k)
    alir.ram.clear()  # beri ruang kepada VAE
    alir.janji.clear()
    c = p.vae.config
    purata, sisihan = (torch.tensor(x).view(1, c.z_dim, 1, 1, 1) for x in (c.latents_mean, c.latents_std))
    for k in kerja:
        lebar, tinggi = saiz(k)
        z = p._unpack_latents(lat[k], tinggi, lebar, p.vae_scale_factor).to(torch.float32)
        yield k, p.image_processor.postprocess(p.vae.decode(z * sisihan + purata, return_dict=False)[0][:, :, 0])[0]


def kandinsky(kerja):
    """Besarkan 4x gambar siap dalam rujukan/besar/<kod>.png (langkah 1 besar_cetak.py; vektor dibuat dalam sesi)."""
    from diffusers import AutoencoderKL
    from PIL import Image
    sys.path.insert(0, snapshot_download("kandinskylab/Kandinsky-ImageSR-2.0-Demo", repo_type="space", revision="b67e076e", local_dir="model/kod-kandinsky",
                                         allow_patterns=["kandinsky_image_sr/*"]))
    d = ambil("kandinskylab/Kandinsky-ImageSR-2.0-Flash", "*.json", "transformer/*", "vae/*")
    from kandinsky_image_sr import KandinskyImageSRBakedTransformer3DModel, KandinskyImageSRPipeline
    p = KandinskyImageSRPipeline(transformer=KandinskyImageSRBakedTransformer3DModel.from_pretrained(d + "/transformer", torch_dtype=DT),
                                 vae=AutoencoderKL.from_pretrained(d + "/vae", torch_dtype=DT))
    for k in kerja:
        yield k, p(Image.open(f"rujukan/besar/{k}.png").convert("RGB"), upscale_factor=4).images[0].convert("L")


MODEL = {"kandinsky": kandinsky, "z-image": zimage, "flux2-klein": flux2, "flux3": partial(flux3, pilih=resipi),
         **{f"flux3-{n}": partial(flux3, langkah=n) for n in LANGKAH}, **{f"flux3r-{n}": partial(flux3, langkah=n, rujuk=True) for n in LANGKAH},
         **{f"flux3p-{n}": partial(flux3, langkah=n, rujuk="pecah") for n in LANGKAH},
         **{f"flux3k-{n}": partial(flux3, langkah=n, tulis=kapsyen) for n in LANGKAH},
         **{f"flux3kr-{n}": partial(flux3, langkah=n, rujuk=True, tulis=sunting) for n in LANGKAH},
         **{f"flux3pratonton-{n}": partial(flux3, langkah=n, tulis=pratonton) for n in LANGKAH},
         **{f"flux3cetakan-{n}": partial(flux3, langkah=n, tulis=cetakan) for n in LANGKAH},
         **{f"flux3warna-{n}": partial(flux3, langkah=n, tulis=berwarna) for n in LANGKAH},
         **{f"flux3tukar-{n}": partial(flux3, langkah=n, rujuk="tukar", tulis=tukar) for n in LANGKAH},
         **{f"flux3semula-{n}": partial(flux3, langkah=n, rujuk="font", tulis=lukis_semula) for n in LANGKAH},
         **{f"flux3pendek-{n}": partial(flux3, langkah=n, tulis=pendek) for n in LANGKAH},
         **{f"flux3panjang-{n}": partial(flux3, langkah=n, tulis=panjang) for n in LANGKAH},
         "hidream-o1": hidream, "longcat-turbo": longcat, "ovis-image": ovis, "nitrofusion2": partial(zimage, nitro=True),
         "moss-4langkah": partial(moss, langkah=4, lora=("akhaliq/MOSS-Image-SFT-4-steps", "lora.safetensors", 1.0)),
         "kromoss": partial(moss, kromoss="diffusion_models/kromoss_bf16_OPD-priming.safetensors",
                            lora=("lodestones/Kromoss", "experimental/opd-priming-8-steps-dmd-lora_cfg-static_46000.safetensors", 1.0)),
         "moss-image": moss, "qwen-image": qwen, "qwen-2langkah": partial(qwen, langkah=2),
         "sensenova-4": partial(sensenova, langkah=4), "sensenova-8": partial(sensenova, langkah=8)}

if __name__ == "__main__":
    torch.set_num_threads(os.cpu_count())
    os.makedirs("out", exist_ok=True)
    with torch.inference_mode():
        for kod, im in MODEL[sys.argv[1]](sys.argv[2].split(",")):
            fail = f"out/{sys.argv[1]}_{kod}.png"
            im.convert("RGB").save(fail)
            catat("SIAP", sys.argv[1], kod, im.size)
            if "GITHUB_TOKEN" in os.environ:
                hantar(fail)
