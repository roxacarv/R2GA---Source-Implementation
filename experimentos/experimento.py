"""Compara variantes do R²GA com o MESMO orçamento de avaliações. Uso: python3 experimento.py [orcamento] [nseeds]"""
import sys, numpy as np
from multiprocessing import Pool
import ga_lab as g

ORC = int(sys.argv[1]) if len(sys.argv) > 1 else 10000
NS = int(sys.argv[2]) if len(sys.argv) > 2 else 20
INST = [(30, 4, 0.5, 1), (60, 4, 1.0, 2), (100, 4, 2.0, 3)]

CFG = {
 'A baseline (oficial)':              dict(pais='vizinhos', sobrev='elite50', cruz=g.cruz_2pontos, mut=g.mut_oficial),
 'A0 baseline sem semente HEFT':      dict(pais='vizinhos', sobrev='elite50', cruz=g.cruz_2pontos, mut=g.mut_oficial, semente_heft=False),
 'B mu+lambda (vizinhos)':            dict(pais='vizinhos', sobrev='mu+lambda', cruz=g.cruz_2pontos, mut=g.mut_oficial),
 'C mu+lambda + torneio':             dict(pais='torneio',  sobrev='mu+lambda', cruz=g.cruz_2pontos, mut=g.mut_oficial),
 'D elite50 + mut gauss (σ=.1, pm=1/n)': dict(pais='vizinhos', sobrev='elite50', cruz=g.cruz_2pontos, mut=g.mut_gauss, mut_kw=dict(sigma=.1)),
 'E elite50 + gauss nos 2 genes':     dict(pais='vizinhos', sobrev='elite50', cruz=g.cruz_2pontos, mut=g.mut_gauss_oficial_like, mut_kw=dict(sigma=.1)),
 'F elite50 + cruz uniforme':         dict(pais='vizinhos', sobrev='elite50', cruz=g.cruz_uniforme, mut=g.mut_oficial),
 'G elite50 + cruz aritmético':       dict(pais='vizinhos', sobrev='elite50', cruz=g.cruz_aritmetico, mut=g.mut_oficial),
 'H elite50 + cruz BLX-0.3':          dict(pais='vizinhos', sobrev='elite50', cruz=g.cruz_blx, mut=g.mut_oficial),
 'I mu+lambda+torneio+unif+gauss':    dict(pais='torneio',  sobrev='mu+lambda', cruz=g.cruz_uniforme, mut=g.mut_gauss, mut_kw=dict(sigma=.1), taxa_cruz=.9),
 'J geracional+torneio+2p+gauss':     dict(pais='torneio',  sobrev='geracional', cruz=g.cruz_2pontos, mut=g.mut_gauss, mut_kw=dict(sigma=.1), taxa_cruz=.9),
}

def job(a):
    nome, ii, s = a
    n, P, ccr, sd = INST[ii]
    return nome, ii, s, g.ga(g.gerar_instancia(n, P, ccr, sd), CFG[nome], ORC, 1000 + s)[0]

if __name__ == '__main__':
    with Pool() as p:
        res = p.map(job, [(k, i, s) for k in CFG for i in range(len(INST)) for s in range(NS)])
    heft = [g.heft(g.gerar_instancia(n, P, c, sd))[0] for n, P, c, sd in INST]
    tab = {k: [[r[3] for r in res if r[0] == k and r[1] == i] for i in range(len(INST))] for k in CFG}
    print(f'orçamento={ORC} avaliações, {NS} sementes. Valor = makespan médio ± dp (menor é melhor); Δ% vs HEFT')
    print('HEFT:', ' | '.join(f'n={INST[i][0]}: {heft[i]:.1f}' for i in range(len(INST))))
    base = tab['A baseline (oficial)']
    for k, v in tab.items():
        cel = []
        for i, x in enumerate(v):
            m = np.mean(x); cel.append(f'{m:7.1f}±{np.std(x):4.1f} ({100*(m-heft[i])/heft[i]:+5.1f}%)')
        print(f'{k:40s}', ' | '.join(cel))
