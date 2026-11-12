"""Carrega os workflows XML do artigo no formato de ga_lab (replica UTIL/genericutils.py:readfile do código oficial):
W[t,u] = runtime / capacidade, capacidades [1,1,2,2,3,3]; C[(pai,filho)] = tamanho do arquivo / (2·1 MiB)."""
import os, numpy as np
from xml.dom import minidom
DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'R2GA')

def carregar(nome):
    root = minidom.parse(os.path.join(DIR, nome)).getElementsByTagName('adag')[0]
    n = int(root.getAttribute('jobCount')); jobs = root.getElementsByTagName('job'); pc = [1, 1, 2, 2, 3, 3]
    W = np.array([[max(float(j.getAttribute('runtime')), 0.001) / c for c in pc] for j in jobs])
    pred = {t: [] for t in range(n)}; C = {}; sem_arq = 0
    for ch in root.getElementsByTagName('child'):
        c = int(ch.getAttribute('ref')[2:])
        for par in ch.getElementsByTagName('parent'):
            p = int(par.getAttribute('ref')[2:]); pred[c].append(p); val = None
            for uses in reversed(jobs[p].getElementsByTagName('uses')):
                if uses.getAttribute('link') == 'output':
                    for u2 in jobs[c].getElementsByTagName('uses'):
                        if u2.getAttribute('link') == 'input' and u2.getAttribute('file') == uses.getAttribute('file'):
                            val = abs(round(float(u2.getAttribute('size')) / (2 * 1048576), 2)); break
                else:
                    break
            if val is None: sem_arq += 1; val = 0.0
            C[(p, c)] = val
    succ = {t: [s for s in range(n) if t in pred[s]] for t in range(n)}
    return dict(n=n, P=6, pred=pred, succ=succ, W=W, C=C, entradas=[t for t in range(n) if not pred[t]], sem_arquivo=sem_arq)

if __name__ == '__main__':
    import ga_lab as g
    for nome in ['Montage_25_0.xml', 'Epigenomics_24_0.xml', 'Ligo_30_0.xml', 'Montage_100_0.xml']:
        I = carregar(nome); print(nome, 'n=', I['n'], 'arestas sem arquivo casado:', I['sem_arquivo'], 'HEFT(rank)=', round(g.heft(I)[0], 3))
