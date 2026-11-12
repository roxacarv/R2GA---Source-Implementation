"""Exp. 5: operadores no nível do escalonamento + busca local (memético). 6 DAGs sintéticos + 3 workflows reais."""
import sys, numpy as np
from multiprocessing import Pool
from scipy.stats import mannwhitneyu
import ga_lab as g, workflows as w
ORC, NS = int(sys.argv[1]), int(sys.argv[2])
SINT = [(30, 4, 0.5, 11), (30, 4, 2.0, 12), (60, 4, 1.0, 13), (60, 8, 2.0, 14), (100, 4, 0.5, 15), (100, 8, 1.0, 16)]
WF = ['Montage_100_0.xml', 'Epigenomics_100_0.xml', 'Ligo_100_0.xml']
NOMES = [f'n{a}P{b}c{c}' for a, b, c, _ in SINT] + [x[:-6] for x in WF]
def inst(i): return g.gerar_instancia(*SINT[i][:3], SINT[i][3]) if i < len(SINT) else w.carregar(WF[i - len(SINT)])
V = dict(pais='vizinhos', sobrev='elite50', cruz=g.cruz_2pontos, mut=g.mut_oficial)
def cfg(**k): d = dict(V); d.update(k); return d
CFG = {'A baseline': cfg(),
 'F1 mut. fenótipo': cfg(mut=g.mut_fenotipo),
 'F2 50% reset + 50% fenótipo': cfg(mut=g.mut_fenotipo, mut_kw=dict(p_reset=.5)),
 'BL baseline + busca local(20)': cfg(bl=20),
 'BL2 F2 + busca local(20)': cfg(mut=g.mut_fenotipo, mut_kw=dict(p_reset=.5), bl=20),
 'S6 μ+λ + F2': cfg(sobrev='mu+lambda', mut=g.mut_fenotipo, mut_kw=dict(p_reset=.5))}
def job(a):
    k, i, s = a; return k, i, s, g.ga(inst(i), CFG[k], ORC, 9000 + s)[0]
if __name__ == '__main__':
    NI = len(NOMES)
    with Pool() as p: res = p.map(job, [(k, i, s) for k in CFG for i in range(NI) for s in range(NS)])
    heft = [g.heft(inst(i))[0] for i in range(NI)]
    T = {k: [np.array([r[3] for r in res if r[0] == k and r[1] == i]) for i in range(NI)] for k in CFG}
    print(f'{ORC} aval., {NS} sementes. Ganho % sobre HEFT; * melhor / ! pior que baseline (p<.05)')
    print(' ' * 30 + ' '.join(x.rjust(11) for x in NOMES) + '   média')
    for k, v in T.items():
        row, gs = [], []
        for i, x in enumerate(v):
            gn = 100 * (heft[i] - x.mean()) / heft[i]; gs.append(gn); m = ' '
            if k != 'A baseline':
                b = T['A baseline'][i]
                if mannwhitneyu(x, b, alternative='less').pvalue < .05: m = '*'
                elif mannwhitneyu(x, b, alternative='greater').pvalue < .05: m = '!'
            row.append(f'{gn:9.2f}%{m}')
        print(f'{k:30s}' + ' '.join(row) + f'  {np.mean(gs):6.2f}%')
