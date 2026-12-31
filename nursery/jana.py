"""Haiwan cat air nursery (asal kita sendiri, teks ditambah kemudian dengan font). FLUX.2 klein 4B (Apache) atas CPU.
guna: jana.py <kod> <benih>. Hasil = blob git, sha dalam status commit "<kod>_<benih>"."""
import base64, gc, io, json, os, sys, time, urllib.request
import torch
from diffusers import Flux2KleinPipeline
from huggingface_hub import snapshot_download

GAYA = ("Soft watercolor nursery illustration on a pure plain white paper background. {a} The painting sits only in the lower half of the "
        "tall page; the whole upper half of the page is completely empty clean white paper. Gentle muted palette of {w}, delicate visible "
        "watercolor washes and soft paper grain, thin fine details, small dark friendly eyes, rosy cheeks, calm sweet expression, tender "
        "children's picture book feeling. White background everywhere, wide white margins on the left and right.")
KERJA = {
    "ZB": GAYA.format(a="A chubby baby zebra with soft warm grey stripes and a fluffy little mane sits in short meadow grass, facing slightly "
                        "to the right, looking up at two small pale butterflies. Low wildflowers and slender grasses grow around its feet.",
                      w="blush pink, peach, lavender and sage green"),
    "HP": GAYA.format(a="A round baby hippo with smooth blue grey skin stands in a shallow pale blue puddle, smiling, with one tiny yellow bird "
                        "resting on its back. Two water lilies and a few soft reeds grow at the edges of the puddle.",
                      w="sky blue, lavender, butter yellow and soft green"),
    "TG": GAYA.format(a="A small tiger cub with peach orange fur and soft brown stripes lies on its tummy with its paws crossed in front and its "
                        "tail curled up, between a few rounded fern leaves and tiny pink flowers.",
                      w="peach, apricot, blush pink and sage green"),
}


def api(laluan, data):
    r = urllib.request.Request(f"https://api.github.com/repos/{os.environ['GITHUB_REPOSITORY']}/{laluan}", json.dumps(data).encode(),
                               {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"], "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(r, timeout=60) as x:
        return json.load(x)


k, benih = sys.argv[1], int(sys.argv[2])
t = time.time()
m = snapshot_download("black-forest-labs/FLUX.2-klein-4B", local_dir="model",
                      allow_patterns=["model_index.json", "scheduler/*", "transformer/*", "vae/*", "text_encoder/*", "tokenizer/*"])
p = Flux2KleinPipeline.from_pretrained(m, transformer=None, vae=None, torch_dtype=torch.bfloat16)
with torch.no_grad():
    emb = p.encode_prompt(KERJA[k])[0]
del p
gc.collect()
print("arahan dibaca", round(time.time() - t), "s", flush=True)
p = Flux2KleinPipeline.from_pretrained(m, text_encoder=None, tokenizer=None, torch_dtype=torch.bfloat16)
im = p(prompt_embeds=emb, width=832, height=1248, num_inference_steps=4, guidance_scale=1.0,
       generator=torch.Generator("cpu").manual_seed(benih)).images[0]
b = io.BytesIO()
im.save(b, "PNG")
sha = api("git/blobs", {"content": base64.b64encode(b.getvalue()).decode(), "encoding": "base64"})["sha"]
api("statuses/" + os.environ["GITHUB_SHA"], {"state": "success", "context": f"{k}_{benih}", "description": sha})
print("SIAP", k, benih, round(time.time() - t), "s", flush=True)
