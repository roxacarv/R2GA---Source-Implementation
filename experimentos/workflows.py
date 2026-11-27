"""Carrega os workflows XML do artigo no formato de ga_lab usando o `readfile` dos autores
(R2GA/UTIL/genericutils.py): 6 unidades, capacidades [1,1,2,2,3,3], tempos com 2 casas.
Apenas converte as matrizes (computação n×6; comunicação n×n, inf = sem aresta)."""
import os, sys, numpy as np
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'R2GA')
sys.path.append(DIR)
_bc, sys.dont_write_bytecode = sys.dont_write_bytecode, True    # não grava __pycache__ em R2GA/
from UTIL.genericutils import readfile
sys.dont_write_bytecode = _bc

def carregar(nome):
    comp, comu = readfile(os.path.join(DIR, nome))
    W = np.array(comp); n, P = W.shape
    pred = {t: [q for q in range(n) if np.isfinite(comu[q][t])] for t in range(n)}
    C = {(q, t): comu[q][t] for t in range(n) for q in pred[t]}
    succ = {t: [s for s in range(n) if t in pred[s]] for t in range(n)}
    return dict(n=n, P=P, pred=pred, succ=succ, W=W, C=C, entradas=[t for t in range(n) if not pred[t]])

if __name__ == '__main__':
    import ga_lab as g
    for nome in ['Montage_25_0.xml', 'Epigenomics_24_0.xml', 'Ligo_30_0.xml', 'Montage_100_0.xml']:
        I = carregar(nome); print(nome, 'n=', I['n'], 'arestas=', len(I['C']), 'HEFT(rank)=', round(g.heft(I)[0], 3))
