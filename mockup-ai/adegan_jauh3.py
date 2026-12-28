"""Pengganti berbingkai untuk 10 bilik jauh yang dahulunya poster tanpa bingkai (Azim 28 Dis: nampak macam ditampal).

Nombor J kekal (M = 1286 + J); adegan sendiri ada dalam adegan_jauh.py.
"""
import jauh
from adegan_jauh import ADEGAN

S = {f"J{i}": jauh._bilik(f"J{i}", *ADEGAN[i - 1]) for i in (11, 12, 15, 23, 27, 31, 39, 43, 51, 56)}


def arahan(no):
    return S[no]["p"]


def jana(p, emb, no, benih):
    return jauh.jana(p, emb, jauh.lakaran(S[no], benih), benih, 3, 4, 480)
