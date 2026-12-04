"""Multiobjetivo (makespan × energia): R²GA com soma ponderada (estilo artigo) vs NSGA-II.

Modelo de energia (consistente com o nível VRF; o código DVFS oficial não estica o tempo pelo nível de VRF):
  cromossomo = 3n reais: n genes de tarefa | n de unidade | n de nível VRF (como em DVFS/geneticscheduler.py)
  nível k -> (V_k, f_k) da tabela oficial [[1.75,1.0],[1.4,.89],[1.2,.8],[.9,.67]]; duração = W / f_k
  energia da tarefa = V²·f·duração = V²·W ; ociosidade: V_min²·f_min·(makespan − ocupação) em cada unidade
"""
import numpy as np
import ga_lab as g

VRF = [(1.75, 1.0), (1.4, 0.89), (1.2, 0.8), (0.9, 0.67)]
L = len(VRF)


def avaliar(inst, cr):
    """-> (makespan, energia)"""
    n, P, W, C, pred = inst['n'], inst['P'], inst['W'], inst['C'], inst['pred']
    ordem, un = g.decodificar(inst, cr[:2 * n])
    livre = [0.0] * P; ocup = [0.0] * P; aft = {}; onde = {}; E = 0.0
    for i, (t, u) in enumerate(zip(ordem, un)):
        V, f = VRF[int(cr[2 * n + i] * L)]
        dur = W[t, u] / f
        est = max([livre[u]] + [aft[q] + (0 if onde[q] == u else C[(q, t)]) for q in pred[t]])
        aft[t] = livre[u] = est + dur; onde[t] = u; ocup[u] += dur; E += V * V * f * dur
    ms = max(aft.values()); Vm, fm = VRF[-1]
    E += sum(Vm * Vm * fm * (ms - o) for o in ocup)
    return ms, E


def semente(inst, nivel, rng):
    """HEFT (ordem/unidades) com todas as tarefas no mesmo nível de VRF."""
    n = inst['n']; _, o, u = g.heft(inst); c = g.codificar(inst, o, u, rng)
    return np.concatenate([c, (nivel + rng.random(n)) / L])


def referencia(inst, rng):
    """pontos de referência por instância: HEFT no nível máx. e no mín."""
    a = avaliar(inst, semente(inst, 0, rng)); b = avaliar(inst, semente(inst, L - 1, rng))
    return a, b


def hipervolume(pts, ref):
    """2D, minimização. pts: lista (ms, E); ref: (ms_ref, E_ref)."""
    p = sorted(x for x in pts if x[0] < ref[0] and x[1] < ref[1]); hv = 0.0; ebest = ref[1]
    for m, e in p:
        if e < ebest: hv += (ref[0] - m) * (ebest - e); ebest = e
    return hv


def nao_dominados(pts):
    pts = sorted(set(pts)); out = []; ebest = np.inf
    for m, e in pts:
        if e < ebest: out.append((m, e)); ebest = e
    return out


# ------------------------------------------------------------ operadores (3 blocos)
def cruz(a, b, n, rng):
    p1 = int(rng.integers(1, n - 1)); p2 = int(rng.integers(2 * n + 1, 3 * n - 1))
    a, b = a.copy(), b.copy(); a[p1:p2], b[p1:p2] = b[p1:p2].copy(), a[p1:p2].copy(); return a, b

def mut(c, n, rng):
    c = c.copy()
    for k in range(3): c[int(rng.integers(k * n, (k + 1) * n))] = rng.random()
    return c


# ------------------------------------------------------------ R²GA soma ponderada (elite 50%, como o oficial)
def ga_ponderado(inst, alpha, orc, seed, refs, N=100, sem=True):
    rng = np.random.default_rng(seed); n = inst['n']; (m0, e0), _ = refs
    def f(c): m, e = avaliar(inst, c); return alpha * m / m0 + (1 - alpha) * e / e0, m, e
    pop = [rng.random(3 * n) for _ in range(N)]; 
    if sem: pop[0] = semente(inst, 0, rng); pop[1] = semente(inst, L - 1, rng)
    R = [f(c) for c in pop]; aval = N; todos = [(r[1], r[2]) for r in R]
    while aval < orc:
        o = np.argsort([r[0] for r in R]); pop = [pop[i] for i in o]; R = [R[i] for i in o]
        fil = []
        for i in range(0, N // 2 - 1, 2):
            x, y = cruz(pop[i], pop[i + 1], n, rng); fil += [mut(x, n, rng), mut(y, n, rng)]
        Rf = [f(c) for c in fil]; aval += len(fil); todos += [(r[1], r[2]) for r in Rf]
        pop = pop[:N // 2] + fil; R = R[:N // 2] + Rf
    return todos


# ------------------------------------------------------------ NSGA-II
def ordenar_nd(F):
    """Frentes não dominadas (minimização). F: (N,2). Devolve rank por indivíduo."""
    N = len(F); dom = [[] for _ in range(N)]; cont = np.zeros(N, int)
    for i in range(N):
        for j in range(N):
            if i != j and (F[i] <= F[j]).all() and (F[i] < F[j]).any(): dom[i].append(j)
            elif i != j and (F[j] <= F[i]).all() and (F[j] < F[i]).any(): cont[i] += 1
    rank = np.full(N, -1); atual = [i for i in range(N) if cont[i] == 0]; r = 0
    while atual:
        prox = []
        for i in atual:
            rank[i] = r
            for j in dom[i]:
                cont[j] -= 1
                if cont[j] == 0: prox.append(j)
        atual = prox; r += 1
    return rank

def crowding(F, rank):
    d = np.zeros(len(F))
    for r in np.unique(rank):
        idx = np.where(rank == r)[0]
        for k in range(2):
            o = idx[np.argsort(F[idx, k])]; d[o[0]] = d[o[-1]] = np.inf
            span = F[o[-1], k] - F[o[0], k]
            if span > 0 and len(o) > 2: d[o[1:-1]] += (F[o[2:], k] - F[o[:-2], k]) / span
    return d

def nsga2(inst, orc, seed, refs, N=100, sem=True, observador=None):
    rng = np.random.default_rng(seed); n = inst['n']
    pop = [rng.random(3 * n) for _ in range(N)]; 
    if sem: pop[0] = semente(inst, 0, rng); pop[1] = semente(inst, L - 1, rng)
    F = np.array([avaliar(inst, c) for c in pop]); aval = N; todos = [tuple(x) for x in F]
    rank = ordenar_nd(F); cd = crowding(F, rank)
    if observador: observador(aval, pop, F)            # só lê a população; não usa o rng
    def torneio():
        i, j = rng.integers(0, N, 2)
        return i if (rank[i], -cd[i]) < (rank[j], -cd[j]) else j
    while aval < orc:
        fil = []
        while len(fil) < N:
            x, y = cruz(pop[torneio()], pop[torneio()], n, rng); fil += [mut(x, n, rng), mut(y, n, rng)]
        fil = fil[:N]; Ff = np.array([avaliar(inst, c) for c in fil]); aval += N; todos += [tuple(x) for x in Ff]
        P2 = pop + fil; F2 = np.vstack([F, Ff]); r2 = ordenar_nd(F2); c2 = crowding(F2, r2)
        sel = sorted(range(len(P2)), key=lambda i: (r2[i], -c2[i]))[:N]
        pop = [P2[i] for i in sel]; F = F2[sel]; rank = r2[sel]; cd = crowding(F, rank)
        if observador: observador(aval, pop, F)
    return todos
