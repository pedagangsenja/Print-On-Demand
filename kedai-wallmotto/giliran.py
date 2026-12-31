"""Giliran muat naik ke wallmotto.com antara SEMUA thread: satu skrip sahaja menyentuh kedai pada satu masa.
Setiap proses menulis fail tuntutannya sendiri di GILIRAN_DIR (folder projek dikongsi); yang paling awal memegang giliran.
Tuntutan luput sendiri selepas LUPUT saat tanpa denyut (thread terhenti), atau serta-merta jika proses di mesin yang sama sudah mati.
Folder dikongsi lambat dikemas kini (~10 s), jadi: tunggu TENANG sebelum memegang, dan semak semula setiap denyut; jika dua skrip
sempat memegang serentak, yang lewat mengalah. Bot Verification (Hostinger) = semua skrip berhenti SEKAT saat.
guna: giliran.py  -> papar siapa memegang giliran."""
import atexit, glob, json, os, sys, threading, time, uuid
DIR = os.environ.get('GILIRAN_DIR', '/mnt/project-files/gudang/giliran-kedai')
_e = lambda n, d: float(os.environ.get('GILIRAN_' + n, d))
TENANG, DENYUT, LUPUT, REHAT, SEKAT = _e('TENANG', 12), _e('DENYUT', 15), _e('LUPUT', 300), _e('REHAT', 90), _e('SEKAT', 1800)


def _mesin():
    f = '/tmp/.giliran-mesin'
    try:
        with open(f, 'x') as h: h.write(uuid.uuid4().hex[:12])
    except FileExistsError: pass
    return open(f).read()


MESIN = _mesin(); ID = f'{MESIN}-{os.getpid()}'; FAIL = f'{DIR}/{ID}.json'
_k = threading.RLock(); _s = {'pegang': False, 'mula': 0.0, 'denyut': 0.0, 'guna': 0.0, 'benang': False}


def _hidup(pid):
    try: os.kill(pid, 0); return True
    except ProcessLookupError: return False
    except PermissionError: return True


def _tulis():
    _s['denyut'] = time.time()
    with open(FAIL + '.tmp', 'w') as h:
        json.dump({'id': ID, 'mesin': MESIN, 'pid': os.getpid(), 'mula': _s['mula'], 'pegang': _s['pegang'], 'denyut': _s['denyut'],
                   'kerja': ' '.join([os.path.basename(sys.argv[0])] + sys.argv[1:])[:120]}, h)
    os.replace(FAIL + '.tmp', FAIL)


def lain():
    """Tuntutan proses lain yang masih hidup; pemegang dahulu, kemudian ikut masa."""
    r = []
    for f in glob.glob(DIR + '/*-*.json'):
        if f == FAIL: continue
        try:
            with open(f) as h: d = json.load(h)
            mati = d['mesin'] == MESIN and not _hidup(d['pid'])
            if mati or time.time() - d['denyut'] > LUPUT:
                if mati or time.time() - d['denyut'] > 10 * LUPUT: os.remove(f)
                continue
            r.append(d)
        except (OSError, ValueError, KeyError): continue
    return sorted(r, key=lambda d: (not d['pegang'], d['mula'], d['id']))


def _kalah(d):
    if d['pegang'] != _s['pegang']: return d['pegang']
    return (d['mula'], d['id']) < (_s['mula'], ID)


def semak_sekat():
    try:
        with open(DIR + '/SEKAT') as h: baki = float(h.read()) + SEKAT - time.time()
    except (OSError, ValueError): return
    if baki > 0:
        print(f'BERHENTI: Hostinger menyekat laman tadi. Cuba semula selepas {int(baki // 60) + 1} minit.', file=sys.stderr, flush=True)
        lepas(); os._exit(3)


def tanda_sekat():
    if os.path.isdir(DIR):
        with open(DIR + '/SEKAT', 'w') as h: h.write(str(time.time()))
    lepas()


def lepas():
    with _k:
        _s['pegang'] = False; _s['mula'] = 0.0
        for f in (FAIL, FAIL + '.tmp'):
            try: os.remove(f)
            except OSError: pass


def _denyut():
    while True:
        time.sleep(DENYUT)
        with _k:
            if not _s['mula']: continue
            try:
                if _s['pegang'] and time.time() - _s['guna'] > REHAT: lepas(); continue
                if _s['pegang'] and any(map(_kalah, lain())): _s['pegang'] = False
                _tulis()
            except OSError as e: print('giliran:', e, file=sys.stderr, flush=True)


def ambil():
    """Panggil sebelum SETIAP permintaan ke kedai; menunggu sehingga giliran sampai."""
    if not os.path.isdir(os.path.dirname(DIR)):
        if not _s['benang']: _s['benang'] = True; print('giliran: folder projek tiada, giliran antara thread TIDAK dijaga', file=sys.stderr, flush=True)
        return
    os.makedirs(DIR, exist_ok=True); semak_sekat(); lapor = 0
    if not _s['benang']: _s['benang'] = True; atexit.register(lepas); threading.Thread(target=_denyut, daemon=True).start()
    while True:
        with _k:
            t = time.time()
            if _s['mula'] and t - _s['denyut'] > LUPUT / 2: lepas()  # mesin pernah dibekukan: tuntutan mungkin sudah luput
            if _s['pegang']: _s['guna'] = t; return
            if not _s['mula']: _s['mula'] = t; _tulis()
            depan = [d for d in lain() if _kalah(d)]
            if not depan and t - _s['mula'] >= TENANG:
                _s.update(pegang=True, guna=t); _tulis(); return
        if depan and t - lapor > 60:
            lapor = t; print('giliran: menunggu', depan[0]['kerja'], flush=True)
        time.sleep(min(2, TENANG / 4)); semak_sekat()


def siap():
    """Panggil selepas setiap permintaan, supaya masa rehat dikira dari akhir permintaan."""
    _s['guna'] = time.time()


if __name__ == '__main__':
    for d in lain(): print('MEMEGANG' if d['pegang'] else 'menunggu', d['kerja'], f"denyut {time.time() - d['denyut']:.0f} s lalu")
    print('tamat senarai'); semak_sekat()
