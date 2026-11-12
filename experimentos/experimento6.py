"""Exp. 6: NSGA-II vs R²GA soma ponderada (5 valores de α) - mesmo orçamento TOTAL de avaliações; métrica = hipervolume.
Uso: python3 experimento6.py ORCAMENTO NSEEDS"""
import sys, pickle, numpy as np
from multiprocessing import Pool
from scipy.stats import mannwhitneyu
import ga_lab as g, moo_lab as m, workflows as w
ORC, NS = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (50000, 15)
ALFAS = (.1, .3, .5, .7, .9)
SUF = '' if (ORC, NS) == (50000, 15) else f'_{ORC}_{NS}'   # evita sobrescrever os resultados oficiais em testes rápidos
SINT = [(30, 4, 1.0, 21), (60, 4, 1.0, 22), (100, 4, 1.0, 23)]; WF = ['Montage_100_0.xml', 'Ligo_100_0.xml']
NOMES = [f'n{a}P{b}' for a, b, _, _ in SINT] + [x[:-6] for x in WF]
def inst(i): return g.gerar_instancia(*SINT[i][:3], SINT[i][3]) if i < len(SINT) else w.carregar(WF[i - len(SINT)])
def refs(i): return m.referencia(inst(i), np.random.default_rng(0))
def job(a):
    alg, i, s = a; I = inst(i); R = refs(i)
    pts = m.nsga2(I, ORC, 100 + s, R) if alg == 'NSGA-II' else sum([m.ga_ponderado(I, al, ORC // len(ALFAS), 100 + s, R) for al in ALFAS], [])
    return alg, i, s, m.nao_dominados(pts)
if __name__ == '__main__':
    with Pool() as p: res = p.map(job, [(a, i, s) for a in ('NSGA-II', 'R2GA-ponderado') for i in range(len(NOMES)) for s in range(NS)])
    pickle.dump(res, open(f'exp6_frentes{SUF}.pkl', 'wb'))
    print(f'{ORC} aval. totais, {NS} sementes. Hipervolume normalizado (maior é melhor). * = NSGA-II melhor (p<.05), ! = pior')
    print(f'{"":16s}' + ''.join(x.rjust(14) for x in NOMES))
    HV = {}
    for alg in ('NSGA-II', 'R2GA-ponderado'):
        row = []
        for i in range(len(NOMES)):
            (m0, e0), (m1, e1) = refs(i); ref = (m1 * 1.05, e0 * 1.05); area = (ref[0] - m0 * .9) * (ref[1] - e1 * .9)
            HV[alg, i] = np.array([m.hipervolume(r[3], ref) / area for r in res if r[0] == alg and r[1] == i])
            row.append(f'{HV[alg, i].mean():.3f}±{HV[alg, i].std():.3f}')
        print(f'{alg:16s}' + ''.join(x.rjust(14) for x in row))
    print(f'{"p NSGA-II>WS":16s}' + ''.join((f'{mannwhitneyu(HV["NSGA-II", i], HV["R2GA-ponderado", i], alternative="greater").pvalue:.4f}').rjust(14) for i in range(len(NOMES))))
    def tam(alg, i): return np.mean([len(r[3]) for r in res if r[0] == alg and r[1] == i])
    print(f'{"|frente| NSGA/WS":16s}' + ''.join(f'{tam("NSGA-II", i):.0f}/{tam("R2GA-ponderado", i):.0f}'.rjust(14) for i in range(len(NOMES))))
