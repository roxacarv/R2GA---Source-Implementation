"""Exp. 2: ajuste de σ, mutação híbrida, steady-state; 6 instâncias, 30 sementes, teste Mann-Whitney vs baseline."""
import sys, numpy as np
from multiprocessing import Pool
from scipy.stats import mannwhitneyu
import ga_lab as g

ORC, NS = 10000, 30
INST = [(30, 4, 0.5, 11), (30, 4, 2.0, 12), (60, 4, 1.0, 13), (60, 8, 2.0, 14), (100, 4, 0.5, 15), (100, 8, 1.0, 16)]
V = dict(pais='vizinhos', sobrev='elite50', cruz=g.cruz_2pontos, mut=g.mut_oficial)
def cfg(**k): d = dict(V); d.update(k); return d
CFG = {
 'A baseline': cfg(),
 'M1 μ+λ vizinhos': cfg(sobrev='mu+lambda'),
 'M2 gauss σ=.02': cfg(mut=g.mut_gauss_oficial_like, mut_kw=dict(sigma=.02)),
 'M3 gauss σ=.05': cfg(mut=g.mut_gauss_oficial_like, mut_kw=dict(sigma=.05)),
 'M4 gauss σ=.10': cfg(mut=g.mut_gauss_oficial_like, mut_kw=dict(sigma=.10)),
 'M5 gauss σ=.20': cfg(mut=g.mut_gauss_oficial_like, mut_kw=dict(sigma=.20)),
 'H1 híbrida 50% reset+gauss .1': cfg(mut=g.mut_hibrida, mut_kw=dict(sigma=.1, p_reset=.5)),
 'H2 híbrida 20% reset+gauss .1': cfg(mut=g.mut_hibrida, mut_kw=dict(sigma=.1, p_reset=.2)),
 'S1 μ+λ + híbrida .2': cfg(sobrev='mu+lambda', mut=g.mut_hibrida, mut_kw=dict(sigma=.1, p_reset=.2)),
 'S2 μ+λ+torneio+híbrida .2': cfg(pais='torneio', sobrev='mu+lambda', mut=g.mut_hibrida, mut_kw=dict(sigma=.1, p_reset=.2)),
 'S3 μ+λ+torneio+unif+híbrida': cfg(pais='torneio', sobrev='mu+lambda', cruz=g.cruz_uniforme, mut=g.mut_hibrida, mut_kw=dict(sigma=.1, p_reset=.2)),
 'S4 elite50+unif+híbrida': cfg(cruz=g.cruz_uniforme, mut=g.mut_hibrida, mut_kw=dict(sigma=.1, p_reset=.2)),
}
def job(a):
    k, i, s = a; n, P, ccr, sd = INST[i]
    return k, i, s, g.ga(g.gerar_instancia(n, P, ccr, sd), CFG[k], ORC, 5000 + s)[0]

if __name__ == '__main__':
    with Pool() as p: res = p.map(job, [(k, i, s) for k in CFG for i in range(len(INST)) for s in range(NS)])
    heft = [g.heft(g.gerar_instancia(n, P, c, sd))[0] for n, P, c, sd in INST]
    T = {k: [np.array([r[3] for r in res if r[0] == k and r[1] == i]) for i in range(len(INST))] for k in CFG}
    print(f'{ORC} avaliações, {NS} sementes. Célula: ganho % sobre o HEFT (média); * = melhor que baseline (p<.05), ! = pior')
    print(' ' * 32 + ' '.join(f'n{n}P{P}c{c}'.rjust(10) for n, P, c, _ in INST) + '   média')
    for k, v in T.items():
        row, gs = [], []
        for i, x in enumerate(v):
            ganho = 100 * (heft[i] - x.mean()) / heft[i]; gs.append(ganho); mark = ' '
            if k != 'A baseline':
                b = T['A baseline'][i]
                if mannwhitneyu(x, b, alternative='less').pvalue < .05: mark = '*'
                elif mannwhitneyu(x, b, alternative='greater').pvalue < .05: mark = '!'
            row.append(f'{ganho:8.2f}%{mark}')
        print(f'{k:32s}' + ' '.join(row) + f'  {np.mean(gs):6.2f}%')
