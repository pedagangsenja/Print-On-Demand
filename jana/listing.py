# Teks produk (listing WooCommerce) dari templat: tiada token Claude setiap design. Claude semak sampel.
# Maklumat format ikut peraturan kedai-halaman-produk (Digital lawan Unframed tidak bercampur).
KECIL = {'a', 'an', 'the', 'and', 'or', 'but', 'of', 'on', 'in', 'to', 'for', 'at', 'by', 'with', 'from', 'as', 'is'}
SAIZ = ['8x10', '11x14', '16x20', '18x24', '24x36']


def tajuk_kes(s):
    w = s.lower().split()
    return ' '.join(x if (i and x in KECIL) else (x[0].upper() + x[1:]) for i, x in enumerate(w))


def ayat_kes(s):
    s = s.lower()
    return s[0].upper() + s[1:]


def produk(did, spec, r):
    L = r['listing']
    tajuk_ayat = tajuk_kes(f"{spec['judul']} {spec['utama']}")
    n = len(spec['senarai'])
    senarai = '\n'.join(f'{i+1}. {ayat_kes(x)}' for i, x in enumerate(spec['senarai']))
    huraian = (
        f"{tajuk_ayat}. A bold, minimalist typography poster with {n} short reminders in clean black capitals on white:\n\n"
        f"{senarai}\n\n"
        "Hang it where you need it most: a home office, a study desk, a gym corner or a dorm room. "
        "The simple black and white layout fits almost any frame and room style.\n\n"
        "Choose your format:\n"
        "- Unframed print: printed and shipped to you in 5 sizes (8x10, 11x14, 16x20, 18x24, 24x36 in). Frame not included.\n"
        "- Digital download: 5 high-resolution JPG files (300 DPI) for 24x36, 18x24, 16x20, 11x14 in and A1, "
        "ready to print at home or at a print shop. No physical item is shipped.\n\n"
        "Photos are for illustration. The frame is not included and print colors can vary slightly. "
        "See exact sizes in the size guide."
    )
    utama = tajuk_kes(spec['utama'])
    tag = [utama.lower() + ' poster', f'{n} things poster'] + L['tag_asas']
    tag = list(dict.fromkeys(t[:20] if len(t) > 20 else t for t in tag))[:13]
    sku = {s: f"{did}-PST-{s.replace('x', '').zfill(4)}" for s in SAIZ}
    sku['digital'] = f'{did}-DIG'
    return dict(
        id=did, seed=r['seed'],
        tajuk=L['tajuk'].format(tajuk=tajuk_ayat)[:140],
        huraian=huraian,
        huraian_pendek=f"{tajuk_ayat}: minimalist black and white typography poster. Unframed print or instant digital download.",
        tag=tag,
        alt=f"Black and white typography poster reading {spec['judul'].title()} {spec['utama'].title()} with a numbered list of {n} reminders",
        sku=sku, harga=L['harga'], harga_sumber=L.get('harga_sumber', ''),
        ayat=[spec['judul'], spec['utama']] + [f'{i+1}. {x}' for i, x in enumerate(spec['senarai'])],
    )


def baris_csv(p):
    row = dict(id=p['id'], tajuk=p['tajuk'], huraian_pendek=p['huraian_pendek'], huraian=p['huraian'],
               tag=', '.join(p['tag']), alt=p['alt'])
    for k, v in p['sku'].items():
        row['sku_' + k] = v
    for k, v in p['harga'].items():
        row['harga_' + k] = v
    return row


def readme_digital(did):
    return (f"{did} - Wallmotto digital download\r\n\r\n"
            "Files (JPG, 300 DPI, sRGB):\r\n"
            "  24x36 in (2:3)  also prints 4x6, 8x12, 12x18, 16x24, 20x30 in\r\n"
            "  18x24 in (3:4)  also prints 6x8, 9x12, 12x16 in\r\n"
            "  16x20 in (4:5)  also prints 8x10 in\r\n"
            "  11x14 in\r\n"
            "  A1 (594x841 mm)  also prints A2, A3, A4, A5\r\n\r\n"
            "For personal use only. Do not resell or share the files.\r\n")
