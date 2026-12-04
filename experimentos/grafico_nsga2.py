"""Figuras do exp. 11 (resultados/convergencia/): boxplot da população do NSGA-II por geração (semente 0) e
hipervolume por geração (15 sementes). Requer exp11_dados.pkl e matplotlib."""
import os, pickle, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

D = pickle.load(open('exp11_dados.pkl', 'rb')); os.makedirs('resultados/convergencia', exist_ok=True)
GER = (0, 5, 15, 50, 150, 499); CORES = ('#1baf7a', '#2a78d6'); TIT = ('DAG de 30 tarefas', 'DAG de 60 tarefas', 'DAG de 100 tarefas')
plt.rcParams.update({'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.alpha': .25, 'font.size': 10})

fig, ax = plt.subplots(2, 3, figsize=(12, 6.4))
for i in range(3):
    f = D['nsga'][i, 0]['fotos']
    for lin, (nome, cor) in enumerate(zip(('makespan da população', 'energia da população'), CORES)):
        a = ax[lin, i]
        bp = a.boxplot([f[g][1][:, lin] for g in GER], patch_artist=True, widths=.62, flierprops=dict(marker='.', ms=3, mec=cor),
                       medianprops=dict(color='black', lw=2), whiskerprops=dict(color=cor), capprops=dict(color=cor))
        for b in bp['boxes']: b.set(facecolor=cor, alpha=.55, edgecolor=cor)
        a.set_xticklabels(GER)
        if i == 0: a.set_ylabel(nome)
    ax[0, i].set_title(TIT[i]); ax[1, i].set_xlabel('geração')
fig.suptitle('NSGA-II: população por geração (uma semente)'); fig.tight_layout()
fig.savefig('resultados/convergencia/nsga2_boxplot.png', dpi=220, bbox_inches='tight'); plt.close(fig)

fig, ax = plt.subplots(1, 3, figsize=(12, 3.8), sharey=True)
for i, a in enumerate(ax):
    C = np.array([[v for _, v in D['nsga'][i, s]['hist']] for s in range(15)])
    a.fill_between(range(C.shape[1]), *np.percentile(C, [25, 75], axis=0), color=CORES[0], alpha=.3, lw=0, label='metade central das 15 sementes')
    a.plot(np.median(C, axis=0), color=CORES[0], lw=2.2, label='mediana'); a.set_title(TIT[i]); a.set_xlabel('geração')
ax[0].set_ylabel('hipervolume da população'); ax[0].legend(loc='lower right', frameon=False)
fig.suptitle('NSGA-II: hipervolume por geração'); fig.tight_layout()
fig.savefig('resultados/convergencia/nsga2_hipervolume.png', dpi=220, bbox_inches='tight')
print('ok')
