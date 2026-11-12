"""Exp. 7: ablação do NSGA-II vs R²GA ponderado. NSGA-II e WS-5α(50k) vêm do exp. 6 (mesmas sementes). Uso: python3 experimento7.py"""
import pickle, time, numpy as np
from multiprocessing import Pool
from scipy.stats import mannwhitneyu
import experimento6 as e6, moo_lab as m
ORC, NS = e6.ORC, e6.NS            # vêm dos mesmos argv do exp. 6 (python3 experimento7.py [ORC NSEEDS])
SUF = e6.SUF
def alfas(k): return tuple(np.linspace(.05, .95, k))
NOVOS = {  # nome: (algoritmo, nº de α, orçamento por execução, sementes?)
 'NSGA-II sem sementes HEFT': ('nsga', 0, ORC, False),
 'WS 10α (5k cada)':          ('ws', 10, ORC // 10, True),
 'WS 20α (2,5k cada)':        ('ws', 20, ORC // 20, True),
 'WS 5α (50k cada=250k tot.)': ('ws', 5, ORC, True),
 'WS 5α sem sementes (10k cada)': ('ws', 5, ORC // 5, False),
}
def job(a):
    nome, i, s = a; tipo, k, orc, sem = NOVOS[nome]; I = e6.inst(i); R = e6.refs(i); t = time.time()
    pts = m.nsga2(I, orc, 100 + s, R, sem=sem) if tipo == 'nsga' else sum([m.ga_ponderado(I, al, orc, 100 + s, R, sem=sem) for al in alfas(k)], [])
    return nome, i, s, m.nao_dominados(pts), time.time() - t
if __name__ == '__main__':
    with Pool() as p: res = p.map(job, [(n, i, s) for n in NOVOS for i in range(len(e6.NOMES)) for s in range(NS)])
    pickle.dump(res, open(f'exp7_frentes{SUF}.pkl', 'wb'))
    r6 = pickle.load(open(f'exp6_frentes{SUF}.pkl', 'rb')); tab = {}
    for alg, nome in (('NSGA-II', 'NSGA-II (exp.6)'), ('R2GA-ponderado', 'WS 5α (10k cada) (exp.6)')):
        for i in range(len(e6.NOMES)): tab[nome, i] = [r[3] for r in r6 if r[0] == alg and r[1] == i]
    for r in res: tab.setdefault((r[0], r[1]), []).append(r[3])
    nomes = ['NSGA-II (exp.6)', 'NSGA-II sem sementes HEFT', 'WS 5α (10k cada) (exp.6)', 'WS 10α (5k cada)', 'WS 20α (2,5k cada)', 'WS 5α (50k cada=250k tot.)', 'WS 5α sem sementes (10k cada)']
    HV = {}
    for n in nomes:
        for i in range(len(e6.NOMES)):
            (m0, e0), (m1, e1) = e6.refs(i); ref = (m1 * 1.05, e0 * 1.05); area = (ref[0] - m0 * .9) * (ref[1] - e1 * .9)
            HV[n, i] = np.array([m.hipervolume(f, ref) / area for f in tab[n, i]])
    print(f'Hipervolume (maior=melhor), {NS} sementes. * = NSGA-II (exp.6) melhor que a linha (p<.05); ! = a linha é melhor')
    print(f'{"":32s}' + ''.join(x.rjust(14) for x in e6.NOMES))
    for n in nomes:
        row = ''
        for i in range(len(e6.NOMES)):
            mk = ' '
            if n != nomes[0]:
                if mannwhitneyu(HV[nomes[0], i], HV[n, i], alternative='greater').pvalue < .05: mk = '*'
                elif mannwhitneyu(HV[nomes[0], i], HV[n, i], alternative='less').pvalue < .05: mk = '!'
            row += f'{HV[n, i].mean():.3f}{mk}'.rjust(14)
        print(f'{n:32s}' + row)
    print('\nTempo médio por execução (s):')
    for n in NOVOS: print(f'  {n:32s}' + ''.join(f'{np.mean([r[4] for r in res if r[0]==n and r[1]==i]):8.1f}' for i in range(len(e6.NOMES))))
