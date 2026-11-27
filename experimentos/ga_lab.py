"""Laboratório da 2ª VA: R²GA (baseline) vs variantes de seleção / cruzamento / mutação.

Instâncias: DAGs aleatórios gerados por gerar_instancia (não são os workflows do artigo). Usadas para
comparar variantes entre si com o mesmo orçamento de avaliações. Codificação/decodificação/aptidão
são idênticas às do R²GA (reais em [0,1), posição relativa no CTS); só mudam os operadores.
"""
import numpy as np


# ---------------------------------------------------------------- instâncias
def gerar_instancia(n, P, ccr=1.0, seed=0):
    rng = np.random.default_rng(seed)
    niveis = max(3, int(np.sqrt(n)))
    nivel = np.sort(rng.integers(0, niveis, n)); nivel[0] = 0; nivel[-1] = niveis
    pred = {t: [] for t in range(n)}
    for t in range(1, n):
        cand = [q for q in range(t) if nivel[q] < nivel[t]]
        if not cand: cand = [t - 1]
        k = min(len(cand), int(rng.integers(1, 4)))
        pred[t] = sorted(rng.choice(cand, k, replace=False).tolist())
    for t in range(1, n - 1):                      # toda tarefa (exceto saída) precisa de sucessor
        if not any(t in pred[s] for s in range(t + 1, n)):
            pred[n - 1].append(t)
    pred[n - 1] = sorted(set(pred[n - 1]))
    succ = {t: [s for s in range(n) if t in pred[s]] for t in range(n)}
    base = rng.uniform(10, 30, n)
    W = base[:, None] * rng.uniform(0.5, 1.5, (n, P))
    C = {(q, t): rng.uniform(0.5, 1.5) * ccr * base.mean() for t in range(n) for q in pred[t]}
    entradas = [t for t in range(n) if not pred[t]]
    return dict(n=n, P=P, pred=pred, succ=succ, W=W, C=C, entradas=entradas)


# ---------------------------------------------------------------- decodificação + aptidão
def decodificar(inst, cr):
    n, P, pred, succ = inst['n'], inst['P'], inst['pred'], inst['succ']
    npend = {t: len(pred[t]) for t in range(n)}
    cts = sorted(inst['entradas'])
    ordem, un = [], []
    for i in range(n):
        t = cts.pop(int(cr[i] * len(cts)))
        ordem.append(t); un.append(int(cr[n + i] * P))
        for s in succ[t]:
            npend[s] -= 1
            if npend[s] == 0:
                cts.append(s)
        cts.sort()
    return ordem, un


def makespan_de(inst, ordem, un):
    W, C, pred = inst['W'], inst['C'], inst['pred']
    livre = [0.0] * inst['P']; aft = {}; onde = {}
    for t, u in zip(ordem, un):
        est = max([livre[u]] + [aft[q] + (0 if onde[q] == u else C[(q, t)]) for q in pred[t]])
        aft[t] = livre[u] = est + W[t, u]; onde[t] = u
    return max(aft.values())


def aptidao(inst, cr):
    return makespan_de(inst, *decodificar(inst, cr))


def heft(inst):
    """HEFT 'de livro' (rank_u por tempo médio). Devolve (makespan, ordem, unidades)."""
    n, P, W, C, succ, pred = inst['n'], inst['P'], inst['W'], inst['C'], inst['succ'], inst['pred']
    rank = {}
    for t in range(n - 1, -1, -1):
        rank[t] = W[t].mean() + max([C[(t, s)] + rank[s] for s in succ[t]] or [0])
    prio = sorted(range(n), key=lambda t: -rank[t])       # decrescente => respeita precedência
    livre = [0.0] * P; aft = {}; onde = {}; un = {}
    for t in prio:
        melhor = None
        for u in range(P):
            est = max([livre[u]] + [aft[q] + (0 if onde[q] == u else C[(q, t)]) for q in pred[t]])
            if melhor is None or est + W[t, u] < melhor[0]: melhor = (est + W[t, u], u)
        aft[t], onde[t] = melhor; livre[onde[t]] = aft[t]; un[t] = onde[t]
    return max(aft.values()), prio, [un[t] for t in prio]


def codificar(inst, ordem, un, rng):
    """Engenharia reversa: (ordem, unidades) -> cromossomo que decodifica de volta nisso."""
    n, P, pred, succ = inst['n'], inst['P'], inst['pred'], inst['succ']
    npend = {t: len(pred[t]) for t in range(n)}
    cts = sorted(inst['entradas']); tg, ug = [], []
    for t, u in zip(ordem, un):
        k = cts.index(t); tg.append((k + rng.random()) / len(cts)); ug.append((u + rng.random()) / P)
        cts.remove(t)
        for s in succ[t]:
            npend[s] -= 1
            if npend[s] == 0: cts.append(s)
        cts.sort()
    return np.array(tg + ug)


# ---------------------------------------------------------------- operadores
def cruz_2pontos(a, b, n, rng):                       # baseline (código oficial)
    p1 = int(rng.integers(1, n - 1)); p2 = int(rng.integers(n + 1, 2 * n - 1))
    a, b = a.copy(), b.copy(); a[p1:p2], b[p1:p2] = b[p1:p2].copy(), a[p1:p2].copy()
    return a, b

def cruz_uniforme(a, b, n, rng):                      # cada gene vem de um pai (moeda)
    m = rng.random(2 * n) < 0.5
    return np.where(m, a, b), np.where(m, b, a)

def cruz_aritmetico(a, b, n, rng):                    # mistura convexa (válida: continua em [0,1))
    w = rng.random(2 * n)
    return w * a + (1 - w) * b, (1 - w) * a + w * b

def cruz_blx(a, b, n, rng, alpha=0.3):                # BLX-α, com recorte para [0,1)
    lo, hi = np.minimum(a, b), np.maximum(a, b); d = hi - lo
    f = lambda: np.clip(rng.uniform(lo - alpha * d, hi + alpha * d), 0, 1 - 1e-12)
    return f(), f()

def mut_oficial(c, n, rng, **_):                      # 1 gene de tarefa + 1 de unidade -> random()
    c = c.copy(); c[int(rng.integers(0, n))] = rng.random(); c[int(rng.integers(n, 2 * n))] = rng.random()
    return c

def mut_gauss(c, n, rng, sigma=0.1, pm=None, **_):    # N(0,σ) em cada gene com prob. pm (padrão 2/(2n))
    pm = 2.0 / (2 * n) if pm is None else pm
    c = c.copy(); m = rng.random(2 * n) < pm
    if not m.any(): m[int(rng.integers(0, 2 * n))] = True
    c[m] = np.clip(c[m] + rng.normal(0, sigma, m.sum()), 0, 1 - 1e-12)
    return c

def mut_gauss_oficial_like(c, n, rng, sigma=0.1, **_): # mesmos 2 genes do oficial, mas perturbação gaussiana
    c = c.copy()
    for i in (int(rng.integers(0, n)), int(rng.integers(n, 2 * n))):
        c[i] = np.clip(c[i] + rng.normal(0, sigma), 0, 1 - 1e-12)
    return c


# ---------------------------------------------------------------- GA genérico (mesmo orçamento de avaliações)
def torneio(pop, fit, k, rng):
    idx = rng.integers(0, len(pop), k); return pop[idx[np.argmin(fit[idx])]]

def sobreviventes_torneio(fit, N, k, rng):
    """Índices dos N sobreviventes: o melhor (elite = 1) + N-1 vencedores de torneios de tamanho k,
    sem reposição (quem vence sai do conjunto, logo ninguém é copiado duas vezes)."""
    elite = int(np.argmin(fit)); resto = [i for i in range(len(fit)) if i != elite]; sel = [elite]
    while len(sel) < N:
        cand = rng.choice(len(resto), k, replace=False)
        v = min(cand, key=lambda j: fit[resto[j]]); sel.append(resto[v])
        resto[v] = resto[-1]; resto.pop()
    return np.array(sel)

def ga(inst, cfg, orcamento, seed, observador=None):
    """cfg: pais = 'vizinhos' | 'torneio'; sobrev = 'elite50' | 'mu+lambda' | 'geracional' | 'elite1_torneio' (k_sobrev);
            cruz, mut = funções; mut_kw = dict; taxa_cruz, taxa_mut; semente_heft = bool"""
    rng = np.random.default_rng(seed); n = inst['n']; N = cfg.get('pop', 100)
    pop = [rng.random(2 * n) for _ in range(N)]
    if cfg.get('semente_heft', True):
        _, o, u = heft(inst); pop[0] = codificar(inst, o, u, rng)
    fit = np.array([aptidao(inst, c) for c in pop]); aval = N
    pop = np.array(pop); hist = [(aval, fit.min())]
    if observador: observador(aval, pop)               # só lê a população; não usa o rng
    while aval < orcamento:
        ordem = np.argsort(fit); pop, fit = pop[ordem], fit[ordem]
        if cfg['sobrev'] == 'elite50':   # baseline: pais = melhores 50%; filhos = outros 50%
            lam = N // 2
        else:                            # mu+lambda / geracional: λ = N filhos
            lam = N
        if cfg['pais'] == 'vizinhos':
            base = pop[:N // 2]          # pares adjacentes do ranking (como o oficial)
            pares = [(base[i % len(base)], base[(i + 1) % len(base)]) for i in range(0, lam, 2)]
        else:
            pares = [(torneio(pop, fit, cfg.get('k', 3), rng), torneio(pop, fit, cfg.get('k', 3), rng))
                     for _ in range(0, lam, 2)]
        filhos = []
        for a, b in pares:
            if rng.random() < cfg.get('taxa_cruz', 1.0): x, y = cfg['cruz'](a, b, n, rng)
            else: x, y = a.copy(), b.copy()
            for z in (x, y):
                if rng.random() < cfg.get('taxa_mut', 1.0): z = cfg['mut'](z, n, rng, prog=aval / orcamento, inst=inst, **cfg.get('mut_kw', {}))
                filhos.append(z)
        filhos = np.array(filhos[:lam]); ff = np.array([aptidao(inst, c) for c in filhos]); aval += len(filhos)
        if cfg['sobrev'] == 'elite50':
            pop, fit = np.vstack([pop[:N // 2], filhos]), np.concatenate([fit[:N // 2], ff])
        elif cfg['sobrev'] == 'mu+lambda':
            tp, tf = np.vstack([pop, filhos]), np.concatenate([fit, ff]); i = np.argsort(tf)[:N]
            pop, fit = tp[i], tf[i]
        elif cfg['sobrev'] == 'elite1_torneio':  # 1 elite + (N-1) por torneio em pais+filhos
            tp, tf = np.vstack([pop, filhos]), np.concatenate([fit, ff])
            i = sobreviventes_torneio(tf, N, cfg.get('k_sobrev', 2), rng); pop, fit = tp[i], tf[i]
        else:  # geracional com 1 elite
            e = np.argmin(fit); pop2, fit2 = filhos[:N - 1], ff[:N - 1]
            pop, fit = np.vstack([pop[e:e + 1], pop2]), np.concatenate([fit[e:e + 1], fit2])
        if cfg.get('bl'):                                  # busca local (memético): só aceita melhora
            b = int(np.argmin(fit))
            for _ in range(cfg['bl']):
                z = mut_fenotipo(pop[b], n, rng, inst=inst, p_reset=0.0); fz = aptidao(inst, z); aval += 1
                if fz < fit[b]: pop[b], fit[b] = z, fz
        hist.append((aval, fit.min()))
        if observador: observador(aval, pop)
    return fit.min(), hist


def diversidade(inst, pop, ref=None):
    """Diversidade da população, medida no escalonamento decodificado (comparável entre tamanhos de população).
    unid  : prob. de 2 indivíduos distintos colocarem a mesma tarefa em unidades diferentes (média nas tarefas)
    ordem : prob. de 2 indivíduos distintos terem tarefas diferentes na mesma posição da ordem (média nas posições)
    unicos: fração de escalonamentos distintos
    gene  : desvio padrão médio por gene (genótipo; população uniforme ≈ 0,289)
    heft  : fração de tarefas na mesma unidade que a HEFT, média na população (precisa de ref=(ordem, unidades))"""
    n, N = inst['n'], len(pop); O = np.empty((N, n), int); U = np.empty((N, n), int)
    for i, c in enumerate(pop):
        o, u = decodificar(inst, c); O[i] = o; U[i, o] = u
    def par(M):
        r = [1 - ((np.bincount(col) / N) ** 2).sum() for col in M.T]
        return float(np.mean(r)) * N / (N - 1)
    d = dict(unid=par(U), ordem=par(O), unicos=len({O[i].tobytes() + U[i].tobytes() for i in range(N)}) / N,
             gene=float(pop.std(axis=0).mean()))
    if ref is not None:
        uh = np.empty(n, int); uh[ref[0]] = ref[1]; d['heft'] = float((U == uh).mean())
    return d

def mut_hibrida(c, n, rng, sigma=0.1, p_reset=0.5, **_):
    """Com prob. p_reset faz o reset uniforme do oficial; senão a perturbação gaussiana."""
    return mut_oficial(c, n, rng) if rng.random() < p_reset else mut_gauss_oficial_like(c, n, rng, sigma=sigma)


def mut_adaptativa(c, n, rng, prog=0.0, s0=0.3, s1=0.02, p_reset=0.5, **_):
    """Híbrida com σ decaindo linearmente de s0 a s1 conforme o orçamento é gasto (prog em [0,1])."""
    return mut_hibrida(c, n, rng, sigma=s0 + (s1 - s0) * prog, p_reset=p_reset)


def mut_fenotipo(c, n, rng, inst=None, p_reset=0.0, **_):
    """Mutação no nível do ESCALONAMENTO (decodifica -> altera -> recodifica):
    50%: move uma tarefa para outra unidade; 50%: troca duas tarefas vizinhas na ordem (se não há dependência).
    Com prob. p_reset usa o reset uniforme do oficial."""
    if p_reset and rng.random() < p_reset:
        return mut_oficial(c, n, rng)
    ordem, un = decodificar(inst, c); ordem, un = list(ordem), list(un)
    k = int(rng.integers(0, n))
    if rng.random() < 0.5 or n < 2:
        un[k] = int((un[k] + rng.integers(1, inst['P'])) % inst['P'])
    else:
        k = min(k, n - 2)
        if ordem[k] not in inst['pred'][ordem[k + 1]]:
            ordem[k], ordem[k + 1] = ordem[k + 1], ordem[k]; un[k], un[k + 1] = un[k + 1], un[k]
    return codificar(inst, ordem, un, rng)
