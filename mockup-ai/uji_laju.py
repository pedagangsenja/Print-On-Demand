"""Uji laju FLUX.2 klein 4B atas CPU GitHub. guna: uji_laju.py torch|torch2|ov|sdcpp (832x1248, 4 langkah)."""
import subprocess, sys, time

W, H = 832, 1248
cara = sys.argv[1]


def sh(c):
    print("$", c, flush=True)
    return subprocess.run(c, shell=True, check=True)


if cara in ("torch", "torch2"):
    sh("pip install -q torch --index-url https://download.pytorch.org/whl/cpu && pip install -q diffusers==0.42.0 transformers accelerate")
    import torch
    from diffusers import Flux2KleinPipeline
    from huggingface_hub import snapshot_download
    torch.set_num_threads(4 if cara == "torch" else 2)
    t = time.time()
    snapshot_download("black-forest-labs/FLUX.2-klein-4B", local_dir="m", allow_patterns=["model_index.json", "scheduler/*", "transformer/*", "vae/*"])
    print("muat turun s", round(time.time() - t), flush=True)
    p = Flux2KleinPipeline.from_pretrained("m", text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16)
    e = torch.randn(1, 512, 7680, dtype=torch.bfloat16)
    for n in (1, 2):
        t = time.time()
        with torch.no_grad():
            p(prompt_embeds=e, width=W, height=H, num_inference_steps=n, guidance_scale=1.0)
        print("KEPUTUSAN", cara, "langkah", n, "saat", round(time.time() - t), flush=True)
elif cara == "ov":
    sh("pip install -q openvino huggingface_hub numpy")
    import numpy as np
    import openvino as ov
    from huggingface_hub import snapshot_download
    snapshot_download("rupeshs/flux2-klein-4b-int4-ov", local_dir="o", allow_patterns=["transformer/*"])
    c = ov.Core()
    m = c.read_model("o/transformer/openvino_model.xml")
    for i in m.inputs:
        print(i.any_name, i.partial_shape, i.element_type, flush=True)
    n = (W // 16) * (H // 16)
    x = {}
    for i in m.inputs:
        k, s = i.any_name, i.partial_shape
        d = [1 if q.is_dynamic else q.get_length() for q in s]
        if k == "hidden_states":
            d = [1, n, 128]
        elif k == "encoder_hidden_states":
            d = [1, 512, 7680]
        elif k in ("img_ids", "txt_ids"):
            d[-2], d[-1] = (n if k == "img_ids" else 512), 4
        x[k] = np.random.rand(*d).astype(i.element_type.to_dtype())
    r = c.compile_model(m, "CPU", {"PERFORMANCE_HINT": "LATENCY"})
    for _ in range(2):
        t = time.time()
        r(x)
        print("KEPUTUSAN ov 1 langkah saat", round(time.time() - t), flush=True)
else:
    sh("git clone -q --recursive --depth 1 https://github.com/leejet/stable-diffusion.cpp s && cmake -S s -B s/b -DCMAKE_BUILD_TYPE=Release -DGGML_NATIVE=ON > /dev/null && cmake --build s/b -j4 --target sd-cli 2>&1 | tail -2")
    sh("pip install -q huggingface_hub")
    from huggingface_hub import hf_hub_download as d
    a = d("leejet/FLUX.2-klein-4B-GGUF", "flux-2-klein-4b-Q8_0.gguf")
    b = d("unsloth/Qwen3-4B-GGUF", "Qwen3-4B-Q4_K_M.gguf")
    v = d("black-forest-labs/FLUX.2-klein-4B", "vae/diffusion_pytorch_model.safetensors")
    t = time.time()
    sh(f"./s/b/bin/sd-cli --diffusion-model {a} --llm {b} --vae {v} -p 'a thin oak poster frame on a cream wall, warm sunlight' --cfg-scale 1.0 --steps 4 -W {W} -H {H} -t 4 -o x.png 2>&1 | grep -aE 'taking|sampling|decode|completed|s/it|error|ERROR' | tail -30")
    print("KEPUTUSAN sdcpp penuh saat", round(time.time() - t), flush=True)
