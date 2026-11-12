"""Exp. 4: workflows reais do artigo (XML). Uso: python3 experimento4.py ORCAMENTO NSEEDS"""
import sys, numpy as np
from multiprocessing import Pool
from scipy.stats import mannwhitneyu
import ga_lab as g, workflows as w
ORC, NS = int(sys.argv[1]), int(sys.argv[2])
ARQ = ['Montage_25_0.xml', 'Epigenomics_24_0.xml', 'Ligo_30_0.xml', 'Montage_100_0.xml', 'Epigenomics_100_0.xml', 'Ligo_100_0.xml']
V = dict(pais='vizinhos', sobrev='elite50', cruz=g.cruz_2pontos, mut=g.mut_oficial)
def cfg(**k): d = dict(V); d.update(k); return d
CFG = {'A baseline': cfg(), 'M1 μ+λ': cfg(sobrev='mu+lambda'),
       'H1 híbrida 50%': cfg(mut=g.mut_hibrida, mut_kw=dict(sigma=.1, p_reset=.5)),
       'AD adaptativa': cfg(mut=g.mut_adaptativa, mut_kw=dict(p_reset=.5)),
       'S5 μ+λ+torneio+adapt.': cfg(pais='torneio', sobrev='mu+lambda', mut=g.mut_adaptativa, mut_kw=dict(p_reset=.5))}
def job(a):
    k, i, s = a; return k, i, s, g.ga(w.carregar(ARQ[i]), CFG[k], ORC, 7000 + s)[0]
if __name__ == '__main__':
    with Pool() as p: res = p.map(job, [(k, i, s) for k in CFG for i in range(len(ARQ)) for s in range(NS)])
    heft = [g.heft(w.carregar(a))[0] for a in ARQ]
    T = {k: [np.array([r[3] for r in res if r[0] == k and r[1] == i]) for i in range(len(ARQ))] for k in CFG}
    print(f'{ORC} aval., {NS} sementes. Ganho % sobre HEFT; * melhor / ! pior que baseline (p<.05)')
    print(' ' * 24 + ' '.join(a[:-6].rjust(14) for a in ARQ) + '   média')
    for k, v in T.items():
        row, gs = [], []
        for i, x in enumerate(v):
            gn = 100 * (heft[i] - x.mean()) / heft[i]; gs.append(gn); m = ' '
            if k != 'A baseline':
                b = T['A baseline'][i]
                if mannwhitneyu(x, b, alternative='less').pvalue < .05: m = '*'
                elif mannwhitneyu(x, b, alternative='greater').pvalue < .05: m = '!'
            row.append(f'{gn:12.2f}%{m}')
        print(f'{k:24s}' + ' '.join(row) + f'  {np.mean(gs):6.2f}%')
