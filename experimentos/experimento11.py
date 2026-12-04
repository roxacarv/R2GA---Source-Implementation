"""Exp. 11: convergência no NSGA-II (DAGs sintéticos do exp. 6, 50 mil avaliações, 15 sementes) e
dados por geração para o vídeo comparativo (instância n30, semente 0: mono elite 50%, mono elite 1 k=3, NSGA-II).
Reexecuta o exp. 6 e confere as frentes. Requer exp6_frentes.pkl. Uso: python3 experimento11.py"""
import pickle, numpy as np
from multiprocessing import Pool
import ga_lab as g, moo_lab as m, experimento6 as e6, experimento8 as e8

ORC, NS, NI = 50000, 15, 3
MONO = ['B pop100 elite50', 'C4 pop100 elite1 k=3, pais torneio3']

def hv(i, pts):
    (m0, e0), (m1, e1) = e6.refs(i); ref = (m1 * 1.05, e0 * 1.05)
    return m.hipervolume(pts, ref) / ((ref[0] - m0 * .9) * (ref[1] - e1 * .9))

def job_nsga(a):
    i, s = a; hist = []; fotos = []
    def obs(aval, pop, F):
        hist.append((aval, hv(i, [tuple(x) for x in F])))
        if s == 0:
            b = int(np.argmin(F[:, 0])); fotos.append((aval, F.copy(), pop[b].copy()))
    todos = m.nsga2(e6.inst(i), ORC, 100 + s, e6.refs(i), observador=obs)
    return i, s, m.nao_dominados(todos), hist, fotos

def job_mono(k):
    I = e6.inst(0); fotos = []
    def obs(aval, pop):
        fit = np.array([g.aptidao(I, c) for c in pop]); fotos.append((aval, fit, pop[int(np.argmin(fit))].copy()))
    final = g.ga(I, e8.CFG[k], ORC, 100, observador=obs)[0]
    return k, final, fotos

if __name__ == '__main__':
    with Pool() as p:
        res = p.map(job_nsga, [(i, s) for i in range(NI) for s in range(NS)])
        mono = p.map(job_mono, MONO)
    antigo = {(r[1], r[2]): r[3] for r in pickle.load(open('exp6_frentes.pkl', 'rb')) if r[0] == 'NSGA-II'}
    iguais = all(np.allclose(r[2], antigo[r[0], r[1]]) if len(r[2]) == len(antigo[r[0], r[1]]) else False for r in res)
    nsga = {(i, s): dict(hist=h, fotos=f) for i, s, _, h, f in res}
    pickle.dump(dict(nsga=nsga, mono={k: (v, f) for k, v, f in mono}, nomes=e6.NOMES[:NI]), open('exp11_dados.pkl', 'wb'))
    L = [f'NSGA-II, {ORC} avaliações, {NS} sementes. Frentes iguais às do exp. 6: {"sim" if iguais else "NÃO"}',
         'Hipervolume da população por geração. Medianas entre sementes. g99: geração com 99% da melhora total.',
         f'{"":8s}{"HV inicial":>12s}{"HV final":>10s}{"gerações":>10s}{"g99":>6s}']
    for i in range(NI):
        C = np.array([[v for _, v in nsga[i, s]['hist']] for s in range(NS)])
        g99 = [int(np.argmax(c >= c[0] + .99 * (c[-1] - c[0]) - 1e-12)) for c in C]
        L.append(f'{e6.NOMES[i]:8s}{np.median(C[:, 0]):12.3f}{np.median(C[:, -1]):10.3f}{C.shape[1] - 1:10d}{np.median(g99):6.0f}')
    L.append(f'\nInstância n30, semente 0 (HEFT = {g.heft(e6.inst(0))[0]:.2f}). Melhor makespan final:')
    L += [f'  {k:40s}{v:8.2f}' for k, v, _ in mono]
    L.append(f'  {"NSGA-II (menor makespan da população)":40s}{nsga[0, 0]["fotos"][-1][1][:, 0].min():8.2f}')
    open('resultados/resultado_exp11_nsga2_convergencia.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
