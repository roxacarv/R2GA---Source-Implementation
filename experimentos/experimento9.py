"""Exp. 9: melhor makespan da frente do NSGA-II (exp. 6) × GA mono-objetivo, mesmas instâncias,
mesmo orçamento (50 mil) e 15 sementes. Nível VRF 0 (f=1) reproduz o modelo de tempo do mono.
Requer exp6_frentes.pkl. Uso: python3 experimento9.py"""
import pickle, numpy as np
from multiprocessing import Pool
from scipy.stats import mannwhitneyu
import ga_lab as g, experimento6 as e6, experimento8 as e8

ORC, NS = 50000, 15
MONO = ['B pop100 elite50', 'C4 pop100 elite1 k=3, pais torneio3']
def job(a):
    k, i, s = a
    return k, i, s, g.ga(e6.inst(i), e8.CFG[k], ORC, 100 + s)[0]

if __name__ == '__main__':
    ni = range(len(e6.NOMES))
    with Pool() as p: res = p.map(job, [(k, i, s) for k in MONO for i in ni for s in range(NS)])
    fr = pickle.load(open('exp6_frentes.pkl', 'rb'))
    X = {(k, i): np.array([r[3] for r in res if r[0] == k and r[1] == i]) for k in MONO for i in ni}
    for i in ni: X['NSGA-II', i] = np.array([min(m for m, _ in r[3]) for r in fr if r[0] == 'NSGA-II' and r[1] == i])
    H = [g.heft(e6.inst(i))[0] for i in ni]
    print(f'{ORC} aval., {NS} sementes. Ganho % do makespan médio sobre o HEFT. * / ! = mono melhor / pior que NSGA-II (p<.05)')
    print(' ' * 40 + ''.join(x.rjust(14) for x in e6.NOMES) + '   média')
    for k in ['NSGA-II'] + MONO:
        row, gs = [], []
        for i in ni:
            gn = 100 * (H[i] - X[k, i].mean()) / H[i]; gs.append(gn)
            row.append(f'{gn:12.2f}%' + (' ' if k == 'NSGA-II' else e8.marca(X[k, i], X['NSGA-II', i])))
        print(f'{k:40s}' + ' '.join(row)[:] + f'  {np.mean(gs):6.2f}%')
