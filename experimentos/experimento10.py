"""Exp. 10: convergência no mono-objetivo, DAGs sintéticos do exp. 8.
Melhor por geração: históricos do exp. 8 (20 sementes). Distribuição da população: reexecução da semente 0
com observador (não altera o rng). Uso: python3 experimento10.py   (requer exp8_parcial_100000_20.pkl)"""
import pickle, numpy as np
from multiprocessing import Pool
import ga_lab as g, experimento8 as e8

ORC, NS = 100000, 20
VAR = ['A pop500 elite50 (paper)', 'B pop100 elite50', 'C1 pop100 elite1 k=2, pais vizinhos',
       'C2 pop100 elite1 k=3, pais vizinhos', 'C3 pop100 elite1 k=2, pais torneio2', 'C4 pop100 elite1 k=3, pais torneio3']
CHAVES = VAR + [v + e8.SEM for v in VAR]
NI = len(e8.SINT)
FRACOES = (0, .01, .03, .1, .33, 1.0)

def job(a):
    k, i = a; I = e8.inst(i); fotos = []; n = [-1]
    def obs(aval, pop):
        n[0] += 1
        while len(fotos) < len(FRACOES) and aval >= FRACOES[len(fotos)] * ORC:
            fotos.append((n[0], np.array([g.aptidao(I, c) for c in pop])))
    hist = g.ga(I, e8.CFG[k], ORC, 8000, observador=obs)[1]
    return k, i, hist, fotos

if __name__ == '__main__':
    R = {r[:3]: r for r in e8.carregar_parcial(f'exp8_parcial_{ORC}_{NS}.pkl')}
    with Pool() as p: res = p.map(job, [(k, i) for k in CHAVES for i in range(NI)])
    iguais = all(np.allclose([f for _, f in h], [f for _, f in R[k, i, 0][3]]) for k, i, h, _ in res)
    fotos = {(k, i): f for k, i, _, f in res}
    curvas = {(k, i): np.array([[f for _, f in R[k, i, s][3]] for s in range(NS)]) for k in CHAVES for i in range(NI)}
    heft = [g.heft(e8.inst(i))[0] for i in range(NI)]
    linhas = [f'{ORC} avaliações, {NS} sementes, DAGs sintéticos. Reexecução da semente 0 igual ao exp. 8: {"sim" if iguais else "NÃO"}',
              'Medianas entre sementes. g99: geração em que 99% da melhora total foi obtida. gult: geração da última melhora.',
              'IQR e distintos: população final da semente 0 (IQR do makespan; fração de valores distintos de makespan).']
    tab = {}
    for i in range(NI):
        linhas.append(f'\n== {e8.NOMES[i]} (HEFT = {heft[i]:.2f})\n{"":52s}{"gerações":>9s}{"g99":>7s}{"gult":>7s}{"final":>10s}{"IQR":>8s}{"distintos":>11s}')
        for k in CHAVES:
            C = curvas[k, i]; fim = C[:, -1]
            g99 = [int(np.argmax(c <= c[0] - .99 * (c[0] - c[-1]) + 1e-9)) for c in C]
            ult = [int(np.argmax(c <= c[-1] + 1e-9)) for c in C]
            pf = fotos[k, i][-1][1]; iqr = np.subtract(*np.percentile(pf, [75, 25])); dist = len(np.unique(pf.round(6))) / len(pf)
            tab[k, i] = dict(ger=C.shape[1] - 1, g99=float(np.median(g99)), ult=float(np.median(ult)), final=float(fim.mean()), iqr=float(iqr), dist=dist)
            t = tab[k, i]
            linhas.append(f'{k:52s}{t["ger"]:9d}{t["g99"]:7.0f}{t["ult"]:7.0f}{t["final"]:10.2f}{t["iqr"]:8.2f}{100 * dist:10.0f}%')
    pickle.dump(dict(var=VAR, sem=e8.SEM, nomes=e8.NOMES[:NI], heft=heft, curvas=curvas, fotos=fotos, tab=tab, fracoes=FRACOES), open('exp10_dados.pkl', 'wb'))
    open('resultados/resultado_exp10_convergencia.txt', 'w').write('\n'.join(linhas) + '\n')
    print('\n'.join(linhas))
