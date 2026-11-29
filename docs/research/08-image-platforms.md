# 08 — Platform jana imej berbayar (poster typography)

Riset 29 Nov 2026. Syarat pengguna: bajet < USD 10/bulan, boleh disambung kepada Claude (API dari sesi cloud **dan** MCP/connector), hasil terus boleh guna (production grade), faham prompt, teks tepat.

Tahap bukti: **R** = rasmi (laman vendor), **P** = pihak ketiga (blog/agregator harga, ujian bebas), **L** = lemah (komen forum seorang, laman bersekutu/SEO). Harga = USD per imej, ~1K px, belum cukai. Sumber harga bercanggah antara satu sama lain; semak laman rasmi sebelum bayar.

Nota: Reddit disekat untuk alat carian sesi ini; pendapat forum diambil daripada Hacker News, forum img.town dan blog ujian.

## Jadual 1 — Perbandingan

| Platform / model | Teks & typography | Faham prompt | Harga/imej | Sambung Claude | Bukti |
|---|---|---|---|---|---|
| OpenAI GPT Image 2 / 2.5 / 2.6 | Teratas kategori teks di Arena; ujian poster: 0 salah eja (2.5) | Terbaik untuk poster berbilang bahagian + edit berbual | 2: low 0.006 · medium 0.053 · high 0.211 (2.5/2.6: tidak ditemui) | API `api.openai.com`; juga di fal.ai | P |
| Ideogram 4 / 4.5 | Kuat untuk poster teks-dahulu, slogan pendek, edit teks dalam imej sedia ada; "Magic/Expand Prompt" punca salah eja dalam 2 ujian | Baik; prompt dikembangkan automatik (matikan) | Turbo 0.03 · Default 0.06 · Quality 0.10 | API `api.ideogram.ai`; fal.ai, Replicate; MCP komuniti | P |
| Google Nano Banana Pro (Gemini 3 Pro Image) | Teks poster jelas, terjemah teks; komen HN: silap kecil di latar | Baik, kuat edit & konsisten watak | 0.134 (1–2K) · 0.24 (4K); fal/Replicate 0.15 | Gemini API; fal.ai | P |
| Google Nano Banana 2 (Gemini 3.1 Flash Image) | Teks boleh dibaca; Arena #14 keseluruhan | Baik | Ikut token; "hingga 40% lebih murah" daripada Pro | Gemini API; fal.ai, OpenRouter | P/L |
| Recraft V4.1 (Flash / Std / Pro) | Didakwa teks tepat; kuat vektor/SVG, logo | Sederhana–baik | Flash 0.007 · V4.1 0.035 · Pro 0.21–0.25; V3 vektor 0.08 | API Recraft; fal.ai; MCP komuniti | P/L |
| ByteDance Seedream 4.5 / 5.0 Flash | Teks berbilang bahasa dalam adegan kompleks boleh dibaca | Baik | 4: ~0.03 · 5.0 Flash 0.018 | BytePlus, Together, fal.ai | P |
| FLUX 2 (Pro / Max / schnell) | Sederhana; schnell lemah untuk teks | Baik untuk foto/ilustrasi | schnell 0.003 · 2 Pro ~0.03 · 2 Max ~0.073 | fal.ai, Replicate; MCP komuniti | P |
| fal.ai (agregator) | Hos hampir semua model di atas, satu kunci API | – | Bayar ikut guna, tiada minimum | HTTPS dari cloud; MCP komuniti `fal-mcp` | P |
| Replicate (agregator) | Hos Ideogram, Recraft, FLUX | – | Selalunya lebih mahal (cth. Ideogram v3 ~0.09 vs fal 0.03) | HTTPS; MCP komuniti `replicate-flux-mcp` | P |
| Canva (connector rasmi claude.ai) | Templat reka bentuk boleh edit, bukan penjana imej mentah | – | Akaun Free pun boleh; ciri ikut pelan | Connector rasmi (sesi ini: perlu sign-in) | R |
| Ideogram langganan web | Sama model Ideogram | – | Plus USD 20/bln (Basic ditutup); top-up USD 4/250 kredit | Tiada sambungan Claude | P |

## Jadual 2 — Paling murah (masih guna untuk poster teks)

| Kedudukan | Pilihan | Harga/imej | ~Imej dengan USD 10 | Catatan |
|---|---|---|---|---|
| 1 | GPT Image 2 **low** (fal.ai / OpenAI) | 0.006 | ~1,600 | Untuk draf/uji layout; kualiti teks pada tahap low belum diuji bebas |
| 2 | Recraft V4.1 Flash (fal.ai) | 0.007 | ~1,400 | Bukti teks lemah; sesuai gaya vektor/ikon |
| 3 | Seedream 5.0 Flash | 0.018 | ~550 | Teks adegan kompleks OK (P) |
| 4 | Ideogram 4 Turbo (fal.ai / API) | 0.03 | ~330 | Pilihan murah paling dipercayai untuk teks-dahulu; matikan Magic Prompt |
| 5 | GPT Image 2 **medium** | 0.053 | ~190 | Titik manis kualiti/harga untuk poster jual |
| – | FLUX schnell | 0.003 | ~3,300 | Paling murah tetapi teks lemah — tidak disyorkan untuk typography |

## Jadual 3 — Paling padu (production grade, faham prompt)

| Kedudukan | Pilihan | Harga/imej | Kenapa orang pilih | Kelemahan dilaporkan |
|---|---|---|---|---|
| 1 | GPT Image 2.x (OpenAI) | 0.053 (medium) – 0.211 (high) | Teratas Arena & Artificial Analysis Nov 2026; ujian poster sekali-jana tanpa salah eja; menang lebih pusingan di forum img.town | Kadang salah eja (komen HN); 2.6 dilatih letak kurang teks; edit melukis semula seluruh poster |
| 2 | Ideogram 4.5 Quality | 0.10 | Blog/pengulas: raja typography, poster teks-dahulu, edit teks setempat | Expand Prompt tambah perkataan rosak; banyak pujian dari laman bersekutu (L) |
| 3 | Nano Banana Pro | 0.134 – 0.24 (4K) | Teks poster jelas, output 4K terus, terjemah teks | Mahal; silap kecil di latar (HN) |

## Keputusan (satu pilihan)

**fal.ai** sebagai platform (satu kunci, bayar ikut guna, muat bajet < USD 10), model lalai **GPT Image 2 medium** untuk poster jual, **Ideogram 4 Turbo** untuk draf/varian teks pendek. Kedua-dua ada di fal.ai, jadi satu kunci sahaja.

Langkah sambung ke sesi cloud ini (belum dibuat):
1. Buat akaun fal.ai, isi kredit USD 5–10.
2. Benarkan hos `fal.run` / `queue.fal.run` dalam rangkaian environment; simpan kunci melalui `request_credential` (bukan dalam chat / repo).
3. Skrip `scripts/` panggil fal.ai seperti HF Spaces sekarang; hasil masuk alur A / SNC (CLAUDE.md peraturan 5).
4. Pilihan MCP: `fal-mcp` (komuniti, bukan rasmi) — semak penyelenggaraan sebelum guna.

Nota cetak: output ~1–2K px; poster besar 300 dpi perlu upscale (harga upscaler belum diriset).
Adobe for creativity (plugin dalam sesi): gen AI dimatikan di Claude, dan sambungan gagal (proxy) — tidak sesuai.

## Sumber
- Senarai/ujian: [diyai.io teks](https://diyai.io/ai-tools/image-generation/best-ai-image-generators-for-text/), [fuser.studio Ideogram 4.5 vs GPT Image 2.5](https://fuser.studio/articles/ideogram-4-5-vs-gpt-image), [img.town forum](https://img.town/t/ideogram-4-gpt-image-2/426), [toolcolumn](https://www.toolcolumn.com/learn/best-ai-image-generator-for-text-in-images), [dupple](https://dupple.com/learn/best-ai-image-generators), [frankx](https://www.frankx.ai/blog/best-ai-image-generators-2026)
- Leaderboard: [Artificial Analysis T2I](https://artificialanalysis.ai/embed/text-to-image-leaderboard/leaderboard/text-to-image), [whatisthelatest.ai](https://whatisthelatest.ai/leaderboards/)
- Forum: [HN ChatGPT Images 2.0](https://news.ycombinator.com/item?id=47852835), [HN Images 2.6](https://news.ycombinator.com/item?id=50372945), [HN Qwen Image 2.1](https://news.ycombinator.com/item?id=49775499)
- Harga: [teamday.ai](https://www.teamday.ai/blog/ai-api-pricing-comparison-2026), [NodeTool](https://nodetool.ai/blog/ai-image-generation-cost), [movcl](https://movcl.com/blog/comparisons/ai-image-api-prices-compared/), [AutoKeyWorder](https://autokeyworder.com/blog/best-ai-image-generators-compared/), [Techsy](https://techsy.io/en/blog/best-ai-image-providers), [developersdigest](https://www.developersdigest.tech/blog/image-video-generation-api-pricing-2026), [usagepricing Ideogram](https://usagepricing.com/blueprint/ideogram), [the-decoder Nano Banana 2](https://the-decoder.com/googles-nano-banana-2-brings-pro-level-image-generation-to-flash-speeds-at-up-to-40-lower-api-cost/), [Ideogram plans](https://docs.ideogram.ai/plans-and-pricing/available-plans), [eesel Ideogram](https://www.eesel.ai/blog/ideogram-pricing)
- Sambungan: [Canva MCP](https://www.canva.com/canva-mcp/), [Claude connector Canva](https://claude.com/marketplace/connectors/canva), [image-gen-mcp](https://lobehub.com/mcp/merlinrabens-image-gen-mcp), [replicate-flux-mcp](https://raw.githubusercontent.com/awkoy/replicate-flux-mcp/master/README.md), [mcp-fal-ai-image](https://glama.ai/mcp/servers/qz2kqbotvf)
