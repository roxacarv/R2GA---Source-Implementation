"""Gráficos do exp. 10 a partir de exp10_dados.pkl. Requer matplotlib. Uso: python3 grafico_convergencia.py"""
import os, pickle, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

D = pickle.load(open('exp10_dados.pkl', 'rb'))
SEL = [(D['var'][0], 'pop 500, elite 50% (artigo)', '#2a78d6'), (D['var'][1], 'pop 100, elite 50%', '#eb6834'),
       (D['var'][4], 'pop 100, elite 1, k=2, pais torneio', '#1baf7a'), (D['var'][5], 'pop 100, elite 1, k=3, pais torneio', '#4a3aa7')]
plt.rcParams.update({'font.size': 8, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True,
                     'grid.color': '#e5e5e5', 'grid.linewidth': .6, 'axes.axisbelow': True})
NI = len(D['nomes'])
SAIDA = 'resultados/convergencia'; os.makedirs(SAIDA, exist_ok=True)
for suf, arq, tit in (('', 'com_heft', 'com semente HEFT'), (D['sem'], 'sem_heft', 'sem semente HEFT')):
    # melhor por geração (mediana das 20 sementes)
    fig, ax = plt.subplots(3, 2, figsize=(7.4, 8.6))
    for i, a in enumerate(ax.flat):
        for k, nome, cor in SEL:
            med = np.median(D['curvas'][k + suf, i], axis=0); x = np.arange(len(med))
            a.plot(x, med, color=cor, lw=1.6, label=nome)
            u = int(np.argmax(med <= med[-1] + 1e-9)); a.plot(u, med[u], 'o', color=cor, ms=6, mec='white', mew=1)
        a.axhline(D['heft'][i], color='#555', lw=1, ls='--', label='HEFT')
        a.set_xscale('symlog', linthresh=10); a.set_xlim(0, 2100); a.set_xticks([0, 10, 100, 1000]); a.set_xticklabels(['0', '10', '100', '1000'])
        a.set_title(D['nomes'][i]); a.set_xlabel('geração (escala logarítmica)'); a.set_ylabel('melhor makespan')
    h, l = ax.flat[0].get_legend_handles_labels()
    fig.suptitle(f'Melhor indivíduo por geração, {tit} (mediana de 20 sementes; ponto = estabilização)', fontsize=9)
    fig.legend(h, l, loc='lower center', ncol=3, frameon=False)
    fig.tight_layout(rect=(0, .055, 1, .975)); fig.savefig(f'{SAIDA}/melhor_{arq}.png', dpi=200); plt.close(fig)
    # distribuição da população (semente 0)
    fig, ax = plt.subplots(NI, len(SEL), figsize=(7.6, 10), sharey='row')
    for i in range(NI):
        for j, (k, nome, cor) in enumerate(SEL):
            a = ax[i, j]; f = D['fotos'][k + suf, i]
            bp = a.boxplot([v for _, v in f], patch_artist=True, widths=.6, flierprops=dict(marker='.', ms=2, mec=cor, alpha=.5),
                           medianprops=dict(color='black', lw=1.2), whiskerprops=dict(color=cor), capprops=dict(color=cor))
            for b in bp['boxes']: b.set(facecolor=cor, alpha=.55, edgecolor=cor)
            a.axhline(D['heft'][i], color='#555', lw=.8, ls='--')
            a.set_xticklabels([str(g) for g, _ in f], rotation=90, fontsize=6); a.tick_params(axis='y', labelsize=6)
            if i == 0: a.set_title(nome.replace(', elite', '\nelite').replace(', pais', '\npais'), fontsize=7)
            if j == 0: a.set_ylabel(D['nomes'][i] + '\nmakespan', fontsize=7)
            if i == NI - 1: a.set_xlabel('geração', fontsize=7)
    fig.suptitle(f'Makespan da população por geração, {tit} (semente 0; linha tracejada = HEFT)', fontsize=9)
    fig.tight_layout(rect=(0, 0, 1, .98)); fig.savefig(f'{SAIDA}/boxplot_{arq}.png', dpi=200); plt.close(fig)
print('ok')
