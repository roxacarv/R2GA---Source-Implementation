"""Exp. 8: população menor, elitismo = 1, demais sobreviventes por torneio,
com e sem a semente HEFT, com medida de diversidade. Mesmo orçamento de avaliações para todas as
variantes (menos filhos por geração = mais gerações).
Uso: python3 experimento8.py ORCAMENTO NSEEDS   (retoma de exp8_parcial_*.pkl se interrompido)"""
import os, sys, pickle, numpy as np
from multiprocessing import Pool
from scipy.stats import mannwhitneyu
import ga_lab as g, workflows as w

SINT = [(30, 4, 0.5, 11), (30, 4, 2.0, 12), (60, 4, 1.0, 13), (60, 8, 2.0, 14), (100, 4, 0.5, 15), (100, 8, 1.0, 16)]
WF = ['Montage_100_0.xml', 'Epigenomics_24_0.xml', 'Ligo_30_0.xml']
NOMES = [f'n{n}P{P}c{c}' for n, P, c, _ in SINT] + [x[:-6] for x in WF]
V = dict(pais='vizinhos', sobrev='elite50', cruz=g.cruz_2pontos, mut=g.mut_oficial, pop=100)
def cfg(**k): d = dict(V); d.update(k); return d
def T(ks, **kw): return cfg(sobrev='elite1_torneio', k_sobrev=ks, **kw)
OFICIAL = 'A pop500 elite50 (paper)'
CFG = {
 OFICIAL: cfg(pop=500),
 'B pop100 elite50': cfg(),
 'C1 pop100 elite1 k=2, pais vizinhos': T(2),
 'C2 pop100 elite1 k=3, pais vizinhos': T(3),
 'C3 pop100 elite1 k=2, pais torneio2': T(2, pais='torneio', k=2),
 'C4 pop100 elite1 k=3, pais torneio3': T(3, pais='torneio', k=3),
}
for N in (50, 200):            # outros tamanhos de população
    CFG[f'B pop{N} elite50'] = cfg(pop=N)
    CFG[f'C1 pop{N} elite1 k=2, pais vizinhos'] = T(2, pop=N)
    CFG[f'C2 pop{N} elite1 k=3, pais vizinhos'] = T(3, pop=N)
COM = list(CFG)
SEM = ' | sem HEFT'
CFG.update({k + SEM: dict(CFG[k], semente_heft=False) for k in COM})
FRACOES = (0, .01, .03, .1, .33, 1.0)          # momentos (fração do orçamento) em que a diversidade é medida

def inst(i): return g.gerar_instancia(*SINT[i][:3], SINT[i][3]) if i < len(SINT) else w.carregar(WF[i - len(SINT)])

def job(a):
    k, i, s, orc = a; I = inst(i); _, o, u = g.heft(I); div = []
    def obs(aval, pop):
        while len(div) < len(FRACOES) and aval >= FRACOES[len(div)] * orc:
            div.append(g.diversidade(I, pop, ref=(o, u)))
    hist = g.ga(I, CFG[k], orc, 8000 + s, observador=obs)[1]
    return k, i, s, hist, div

def carregar_parcial(arq):
    res = []
    if os.path.exists(arq):
        with open(arq, 'rb') as f:
            while True:
                try: res.append(pickle.load(f))
                except Exception: break
    return res

def marca(x, b):
    if mannwhitneyu(x, b, alternative='less').pvalue < .05: return '*'
    if mannwhitneyu(x, b, alternative='greater').pvalue < .05: return '!'
    return ' '

def relatorio(res, ORC, NS):
    R = {(r[0], r[1], r[2]): r for r in res}; ni = range(len(NOMES))
    heft = [g.heft(inst(i))[0] for i in ni]
    L = max(len(k) for k in CFG) + 1
    cab = ' ' * L + ' '.join(x[:14].rjust(15) for x in NOMES) + '   média'
    print(f'{ORC} avaliações, {NS} sementes. Ganho % do makespan médio sobre o HEFT (maior é melhor).')
    print('* melhor / ! pior que a base (Mann-Whitney p<.05, sem correção para comparações múltiplas)')
    for corte in sorted({ORC // 10, ORC // 3, ORC}):
        X = {(k, i): np.array([min(f for a, f in R[k, i, s][3] if a <= max(corte, R[k, i, s][3][0][0])) for s in range(NS)])
             for k in CFG for i in ni}
        grupos = [('com HEFT, base = B pop100', COM, lambda k: 'B pop100 elite50'),
                  ('sem HEFT, base = B pop100 sem HEFT', [k + SEM for k in COM], lambda k: 'B pop100 elite50' + SEM),
                  ('sem HEFT, base = A sem HEFT', [k + SEM for k in COM], lambda k: OFICIAL + SEM),
                  ('sem HEFT, base = a MESMA variante com HEFT', [k + SEM for k in COM], lambda k: k[:-len(SEM)])]
        for titulo, chaves, base_de in grupos:
            print(f'\n== até {corte} avaliações | {titulo}\n{cab}')
            for k in chaves:
                row, gs = [], []
                for i in ni:
                    b = base_de(k); gn = 100 * (heft[i] - X[k, i].mean()) / heft[i]; gs.append(gn)
                    row.append(f'{gn:13.2f}%' + (' ' if b == k else marca(X[k, i], X[b, i])))
                print(f'{k:{L}s}' + ' '.join(row) + f'  {np.mean(gs):6.2f}%')
    print('\n== avaliações até o melhor ficar abaixo do makespan da HEFT (mediana; - = metade ou mais não supera)\n' + cab[:-8])
    for k in CFG:
        row = []
        for i in ni:
            v = np.median([next((a for a, f in R[k, i, s][3] if f < heft[i] - 1e-9), np.inf) for s in range(NS)])
            row.append(('-' if np.isinf(v) else f'{v:.0f}').rjust(15))
        print(f'{k:{L}s}' + ' '.join(row))
    nomes = dict(unid='diversidade de unidade (0 = todos iguais)', ordem='diversidade de ordem (0 = todos iguais)',
                 unicos='fração de escalonamentos distintos', gene='desvio padrão médio por gene (uniforme = 0,289)',
                 heft='fração de tarefas na mesma unidade que a HEFT (acaso = 1/P)')
    print('\n######## DIVERSIDADE (média sobre instâncias e sementes) por fração do orçamento')
    for m, titulo in nomes.items():
        print(f'\n== {titulo}\n' + ' ' * L + ''.join(f'{100 * f:7.0f}%' for f in FRACOES))
        for k in CFG:
            v = [np.mean([R[k, i, s][4][t][m] for i in ni for s in range(NS)]) for t in range(len(FRACOES))]
            print(f'{k:{L}s}' + ''.join(f'{x:8.3f}' for x in v))
    print('\nGerações até o fim do orçamento:')
    for k in COM: print(f'  {k:{L}s}{len(R[k, 0, 0][3]) - 1}')

if __name__ == '__main__':
    ORC, NS = int(sys.argv[1]), int(sys.argv[2]); arq = f'exp8_parcial_{ORC}_{NS}.pkl'
    res = carregar_parcial(arq); feitos = {r[:3] for r in res}
    jobs = [(k, i, s, ORC) for s in range(NS) for k in CFG for i in range(len(NOMES)) if (k, i, s) not in feitos]
    print(f'{len(feitos)} prontos, {len(jobs)} a executar', file=sys.stderr, flush=True)
    with Pool() as p, open(arq, 'wb') as f:
        for r in res: pickle.dump(r, f)
        for j, r in enumerate(p.imap_unordered(job, jobs), 1):
            res.append(r); pickle.dump(r, f); f.flush()
            if j % 200 == 0: print(f'{j}/{len(jobs)}', file=sys.stderr, flush=True)
    relatorio(res, ORC, NS)
