"""QC automatik dengan model Hugging Face (CPU) dalam GitHub Actions. Model dimuat turun dari huggingface.co
(awam, tiada token); HF TIDAK dipakai untuk simpan fail (polisi HF, keputusan storan 15 Dis).

  ayat   : MiniLM (sentence-transformers/all-MiniLM-L6-v2) -> pendua sama maksud dalam senarai ayat (>= 0.85 tajuk,
           ikut judul + kata utama) + hampir petikan terkenal (dataset Abirate/english_quotes, >= 0.85). TANDA sahaja.
  mockup : H5 Florence-2 OCR (florence-community/Florence-2-base), port qc/skrip/semak_teks_mockup.py (k65, Azim 10 Dis):
           baca teks design rata + teks dalam bukaan Q setiap mockup (diluruskan), banding. sama < 0.9 = RAGU.
           Sampel 5% (min 3) LULUS + semua RAGU -> senarai untuk mata Claude.

Guna:
  python jana/qc/qc_hf.py ayat   --ayat AYAT.json --keluar LAPORAN.json
  python jana/qc/qc_hf.py mockup --seed jana/seed/SD040 --keluar-jana OUT --laporan LAPORAN_JANA.json --log LOG.json
"""
import argparse, difflib, itertools, json, os, random, re, time
from PIL import Image

norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())


def ayat(o):
    import torch
    from transformers import AutoTokenizer, AutoModel
    from huggingface_hub import hf_hub_download
    A = json.load(open(o.ayat))
    teks = [f"{a['judul']} {a['utama']}" for a in A]
    MID = 'sentence-transformers/all-MiniLM-L6-v2'
    tk = AutoTokenizer.from_pretrained(MID); m = AutoModel.from_pretrained(MID).eval()

    def emb(L):
        out = []
        for i in range(0, len(L), 128):
            x = tk(L[i:i + 128], padding=True, truncation=True, max_length=64, return_tensors='pt')
            with torch.no_grad():
                h = m(**x).last_hidden_state
            out.append(torch.nn.functional.normalize((h * x.attention_mask[..., None]).sum(1) / x.attention_mask.sum(1, keepdim=True), dim=1))
        return torch.cat(out)
    E = emb(teks); S = E @ E.T
    pend = [dict(skor=round(float(S[i, j]), 3), a=i + 1, b=j + 1, teks_a=teks[i], teks_b=teks[j])
            for i, j in itertools.combinations(range(len(teks)), 2) if S[i, j] >= o.pendua]
    # pendua item senarai yang sama tepat dalam poster berbeza (biasa, hanya dikira)
    sama_tepat = [(i + 1, j + 1) for i, j in itertools.combinations(range(len(teks)), 2) if norm(teks[i]) == norm(teks[j])]
    qp = hf_hub_download('Abirate/english_quotes', 'quotes.jsonl', repo_type='dataset')
    q = [json.loads(l) for l in open(qp)]
    Q = emb([x['quote'].strip('“”" ') for x in q]); R = E @ Q.T; v, ix = R.max(1)
    pet = [dict(skor=round(float(v[i]), 3), no=i + 1, ayat=teks[i], petikan=q[int(ix[i])]['quote'][:160],
                penulis=q[int(ix[i])].get('author', '')) for i in range(len(teks)) if v[i] >= o.petikan]
    r = dict(jumlah=len(teks), had_pendua=o.pendua, had_petikan=o.petikan, sama_tepat=sama_tepat,
             pendua=sorted(pend, key=lambda x: -x['skor']), petikan=sorted(pet, key=lambda x: -x['skor']))
    json.dump(r, open(o.keluar, 'w'), indent=1, ensure_ascii=False)
    print(f"{len(teks)} ayat; {len(sama_tepat)} sama tepat; {len(pend)} pasangan hampir sama; {len(pet)} hampir petikan terkenal")


def mockup(o):
    import torch
    from transformers import AutoProcessor, Florence2ForConditionalGeneration
    torch.set_num_threads(os.cpu_count())
    r = json.load(open(os.path.join(o.seed, 'resipi.json')))
    TQ = {t['id']: t['Q'] for t in r['mockup']['templat']}
    lap = json.load(open(o.laporan))
    MID = 'florence-community/Florence-2-base'
    m = Florence2ForConditionalGeneration.from_pretrained(MID).eval(); pr = AutoProcessor.from_pretrained(MID)

    def ocr(im):
        x = pr(text='<OCR>', images=im, return_tensors='pt')
        with torch.no_grad():
            g = m.generate(input_ids=x['input_ids'], pixel_values=x['pixel_values'], max_new_tokens=200, num_beams=3)
        return norm(pr.batch_decode(g, skip_special_tokens=True)[0])
    log = []; t0 = time.time()
    for d in lap['design']:
        if d['status'] == 'DITOLAK':
            continue
        did = d['id']; dw = os.path.join(o.keluar_jana, r['seed'], did, 'web')
        asal = norm(' '.join([d['ayat']['judul'], d['ayat']['utama']] + [f'{i+1} {x}' for i, x in enumerate(d['ayat']['senarai'])]))
        im = Image.open(os.path.join(dw, f'{did}-flat.webp')).convert('RGB'); im.thumbnail((768, 768))
        od = ocr(im)
        s_ayat = round(difflib.SequenceMatcher(None, asal, od).ratio(), 3)
        for f in sorted(x for x in os.listdir(dw) if re.match(rf'{did}_M\d_', x)):
            tid = f.split('_')[-1][:-4]
            sebab = []
            try:
                mk = Image.open(os.path.join(dw, f)).convert('RGB'); W, H = mk.size
                A, B, C, D = TQ[tid]
                mk = mk.transform((512, 768), Image.QUAD, [A[0]*W, A[1]*H, D[0]*W, D[1]*H, C[0]*W, C[1]*H, B[0]*W, B[1]*H], Image.BICUBIC)
                om = ocr(mk); s = round(difflib.SequenceMatcher(None, od, om).ratio(), 3)
                if s < o.had:
                    sebab.append(f'teks mockup tidak sama design ({s})')
            except Exception as ex:
                om, s = '', 0; sebab.append('ralat: ' + str(ex)[:80])
            if s_ayat < o.had:
                sebab.append(f'design tidak sama ayat asal ({s_ayat})')
            log.append(dict(id=f[:-4], design=did, templat=tid, sama=s, sama_ayat=s_ayat, teks_mockup=om,
                            h5='RAGU' if sebab else 'LULUS', sebab=sebab))
        print(did, 'ayat', s_ayat, flush=True)
    lulus = [e for e in log if e['h5'] == 'LULUS']
    random.seed(len(log)); n = min(len(lulus), max(3, round(o.sampel * len(log))))
    samp = {e['id'] for e in random.sample(lulus, n)} if lulus else set()
    for e in log:
        e['mata'] = 'ragu' if e['h5'] == 'RAGU' else ('sampel' if e['id'] in samp else '')
    ring = dict(jumlah=len(log), lulus=len(lulus), ragu=len(log) - len(lulus), sampel_mata=len(samp), saat=round(time.time() - t0),
                untuk_mata=[e['id'] for e in log if e['mata']])
    json.dump(dict(ringkasan=ring, peraturan='k65 (Azim 10 Dis 2026)', had=o.had, log=log), open(o.log, 'w'), indent=1, ensure_ascii=False)
    print(json.dumps(ring))


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('mod', choices=['ayat', 'mockup'])
    a.add_argument('--ayat'); a.add_argument('--keluar')
    a.add_argument('--pendua', type=float, default=0.85); a.add_argument('--petikan', type=float, default=0.85)
    a.add_argument('--seed'); a.add_argument('--keluar-jana'); a.add_argument('--laporan'); a.add_argument('--log')
    a.add_argument('--had', type=float, default=0.9); a.add_argument('--sampel', type=float, default=0.05)
    o = a.parse_args()
    ayat(o) if o.mod == 'ayat' else mockup(o)
