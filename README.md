# Source-Code
Appendix 1.py: determine the average scheduling time (convergence time) and average makespan；

Compare_ms.py: compare makespan at the same scheduling time ；

Compare_st.py: compare scheduling time at the same makespan；

illustrative example.py: Illustrative examples from section 5 of the text

sample chromosome.py: Gantt chart of the decoded chromosomes of the samples in the text

---

# Fork: ajustes de execução e experimentos de melhoria do R²GA

Este fork preserva a implementação original acima e adiciona: (1) ajustes mínimos para execução em Linux, (2) um laboratório de experimentos em `experimentos/` e (3) os resultados registrados em `experimentos/resultados/`. Marcadores usados: **[C]** verificado no código, **[M]** medido nos experimentos, **[I]** interpretação sem confirmação dos autores.

## Estrutura adicionada

| Caminho | Conteúdo |
|---|---|
| `experimentos/ga_lab.py` | Instâncias, decodificação, aptidão, HEFT, operadores (cruzamento, mutação) e GA genérico com seleção configurável |
| `experimentos/moo_lab.py` | Modelo de energia por nível VRF, hipervolume, R²GA de soma ponderada e NSGA-II |
| `experimentos/workflows.py` | Leitor dos XMLs de `R2GA/` (mesma regra de `readfile` em `R2GA/UTIL/genericutils.py`) |
| `experimentos/experimento*.py` | Experimentos 1 a 7 |
| `experimentos/resultados/` | Saídas textuais dos experimentos |
| `experimentos/slides/` | `R2GA_2VA_experimentos` (resumo dos 7 experimentos) e `R2GA_multiobjetivo` (do mono-objetivo ao NSGA-II com Pareto), em `.pptx` e `.pdf`, com os scripts geradores `build_2va.js` e `build_multiobjetivo.js` |

## Ajustes no código dos autores

Linhas alteradas em `R2GA/` levam o marcador `[AJUSTE]`. O algoritmo (codificação, operadores, população, gerações) permanece inalterado. `DVFS/` não foi alterado.

| Arquivo | Problema | Ajuste |
|---|---|---|
| `SCHEDULER/task/{geneticscheduler,HGAscheduler,NGAscheduler,LWSGAscheduler,Evolutionscheduler,wolfscheduler}.py` | `sys.stdout = Logger('D:/pycpp/...')` no corpo da classe (caminho Windows) | Linha comentada |
| `SCHEDULER/task/{geneticscheduler,HGAscheduler,NGAscheduler,LWSGAscheduler,Evolutionscheduler}.py` | O contador de gerações `k` só avançava com o arquivo de saída `'Appendix 1.txt'`; o laço de `illustrative example.py` não terminava | `k` avança sempre, exceto nos modos `Appendix 3.txt` e `Appendix 4.txt` (parada por alvo de makespan ou de tempo) |
| `SCHEDULER/task/__init__.py` | Importa `cpopscheduler` e `poshscheduler`, ausentes do repositório (`ImportError`) | Imports comentados |
| `UTIL/genericutils.py` (`calculate_cost`) | Matriz de custo desativada em `init_application` (`KeyError` no HEFT) | `.get(processador, 0.0)`; o custo não entra no makespan |
| `SCHEDULER/task/heftscheduler.py` | `return lista.extend(outra)` devolve `None` | `return temp_task_id, temp_processor_id` |

Verificação com `illustrative example.py` (8 tarefas, 3 unidades, população 500, 300 gerações): HEFT 85 e R²GA 66, iguais à Tabela V do artigo. O tempo do R²GA foi 7,5 s, contra 0,104 s reportado no artigo.

## Parâmetros e operadores do código dos autores

- **Mutação [C]:** `geneticscheduler.py`, função `mutate`: `p[pos1] = random.random()` e `p[pos2] = random.random()`, com um gene de tarefa e um de unidade. É reset uniforme. Não há mutação gaussiana em nenhum arquivo do R²GA.
- **Taxas [C]:** cruzamento e mutação aplicados a todo filho (taxa efetiva 1,0).
- **Seleção [C]:** população 500, 300 gerações, elite de 50% (250), pais formados por pares vizinhos do ranking, nova população igual à elite mais os filhos mutados. Pontos de corte do cruzamento em `[1, n-2]` (tarefas) e `[n+1, 2n-2]` (unidades). O artigo não informa esses valores.
- **Semente HEFT [I]:** `rank_up_value` é calculado apenas para NGA e HGA. O HEFT do código e a semente do R²GA usam a ordem dos IDs com escolha pelo menor EFT (makespan 85 no exemplo). O HEFT por rank resulta em 88.
- **DVFS [C][I]:** em `DVFS/SCHEDULER/task/geneticscheduler.py`, `finish_time = start_time + computation_time[processor]`, sem efeito do nível VRF na duração. A energia (`UTIL/genericutils.py`, `runningEnergyInVRF`) usa `V² * f * (W * fmax / f)`, proporcional a `V²`. O menor nível reduz a energia sem aumentar o makespan, de modo que os dois objetivos não entram em conflito nesse código. A aptidão é `0,9 * makespan + 0,1 * energia`, sem normalização e sem dominância de Pareto.

## Metodologia dos experimentos

- Orçamento medido em avaliações da função de aptidão. 10 mil avaliações para testes rápidos; 100 mil, próximo ao orçamento do código oficial (cerca de 150 mil).
- 15 a 30 sementes por configuração. Teste de Mann-Whitney contra a linha de base (p < 0,05).
- Mono-objetivo: ganho percentual do makespan médio sobre o HEFT por rank. Multiobjetivo: hipervolume normalizado.
- Instâncias: DAGs aleatórios (30, 60 e 100 tarefas, 4 a 8 unidades) gerados por `gerar_instancia`, e workflows XML do artigo (Montage, Epigenomics, Ligo; 6 unidades, capacidades `[1,1,2,2,3,3]`).
- Linha de base: elite de 50%, pais vizinhos no ranking, cruzamento de 2 pontos, mutação por reset uniforme, semente HEFT.

## Resultados

### Mono-objetivo (experimentos 1 a 5)

| Exp. | Variantes | Condições | Resultado [M] |
|---|---|---|---|
| 1 | μ+λ, torneio, mutação gaussiana, cruzamentos uniforme, aritmético e BLX | 3 DAGs, 10 mil avaliações, 20 sementes, sem teste estatístico | Exploratório. Cruzamentos aritmético e BLX pioram o resultado. A indicação favorável à gaussiana foi revertida no exp. 2 |
| 2 | Ajuste de σ, mutação híbrida (reset + gaussiana) | 6 DAGs, 10 mil avaliações, 30 sementes | Gaussiana pura pior que o reset (σ=0,02: 1,63%; σ=0,20: 5,14%; baseline: 5,41%). Híbrida: 5,53%. μ+λ + torneio + híbrida: 5,61% |
| 3 | Mesmas variantes, mutação adaptativa | 6 DAGs, 100 mil avaliações, 20 sementes | Baseline 7,51%; μ+λ 7,53%; μ+λ + torneio + adaptativa 7,44%; híbridas 6,77% a 7,22%; gaussiana σ=0,2 6,67% |
| 4 | μ+λ, híbrida, adaptativa, μ+λ + torneio + adaptativa | 6 workflows do artigo, 100 mil avaliações, 20 sementes | Todas dentro de ±0,1 p.p. do baseline (média 2,74%) |
| 5 | Mutação no nível do escalonamento, busca local no melhor indivíduo | 6 DAGs e 3 workflows, 100 mil avaliações, 20 sementes | Baseline 5,28%; variantes 4,57% a 5,11%; várias significativamente piores |

Ganho do baseline sobre o HEFT por rank nos workflows (exp. 4): Epigenomics_24 9,13%, Ligo_30 5,76%, Montage_25 0,21%, Montage_100 0,63%, Ligo_100 0,53%, Epigenomics_100 0,14%.

Conclusões do bloco mono-objetivo:

- Nenhuma das cerca de 20 variantes superou o R²GA original com 100 mil avaliações.
- A vantagem da mutação híbrida com 10 mil avaliações inverte com 100 mil. O efeito depende do orçamento [I: mais exploração favorece o início da busca e prejudica a convergência final].
- Cruzamentos que misturam valores reais (aritmético, BLX) pioram o resultado [I: cada gene representa uma escolha discreta].
- A semente HEFT é determinante em instâncias grandes (sem ela, 16,7% pior em n=100 no exp. 1).

### Multiobjetivo: makespan x energia (experimentos 6 e 7)

**Modelo de energia (`moo_lab.py`).** Cromossomo com 3n genes (tarefa, unidade, nível VRF). Tabela VRF do código DVFS `[(1,75; 1,0), (1,4; 0,89), (1,2; 0,8), (0,9; 0,67)]`, nível 0 de maior frequência. Duração = `W / f`. Energia da tarefa = `V² * W`. Ociosidade = `V_min² * f_min * (makespan - ocupação)` em todas as unidades. No DAG de 30 tarefas, o HEFT no nível máximo resulta em (makespan 325; energia 1997) e no nível mínimo em (467; 1013).

**Algoritmos.** NSGA-II (torneio por rank e distância de aglomeração, sobreviventes μ+λ, cruzamento de 2 pontos nos 3 blocos, mutação reset em um gene por bloco) contra R²GA de soma ponderada (elite de 50%, 5 valores de α, objetivos normalizados pelo HEFT). Mesmo orçamento total de avaliações (50 mil); todos os pontos avaliados entram na frente. Ambos recebem duas sementes HEFT (níveis máximo e mínimo).

**Experimento 6** (hipervolume, 15 sementes, p < 0,0001 em todas as instâncias):

| | n30 | n60 | n100 | Montage_100 | Ligo_100 |
|---|---|---|---|---|---|
| NSGA-II | 0,766 | 0,648 | 0,643 | 0,616 | 0,520 |
| R²GA ponderado (5 α) | 0,710 | 0,550 | 0,530 | 0,511 | 0,412 |

Tamanho médio da frente: 55 a 187 pontos (NSGA-II) contra 38 a 74 (ponderado).

**Experimento 7 (ablação)** (hipervolume):

| Variante | n30 | n60 | n100 | Montage_100 | Ligo_100 |
|---|---|---|---|---|---|
| NSGA-II | 0,766 | 0,648 | 0,643 | 0,616 | 0,520 |
| Ponderado 5 α | 0,710 | 0,550 | 0,530 | 0,511 | 0,412 |
| Ponderado 10 α | 0,677 | 0,569 | 0,546 | 0,527 | 0,432 |
| Ponderado 20 α | 0,632 | 0,550 | 0,543 | 0,549 | 0,448 |
| Ponderado 5 α, 250 mil avaliações | 0,774 | 0,600 | 0,590 | 0,520 | 0,414 |
| NSGA-II sem sementes HEFT | 0,636 | 0,465 | 0,498 | 0,419 | 0,382 |
| Ponderado 5 α sem sementes | 0,597 | 0,405 | 0,387 | 0,443 | 0,402 |

- O NSGA-II supera todas as versões do ponderado em 4 de 5 instâncias, inclusive com 5 vezes o orçamento (empate em n30).
- As sementes HEFT respondem por parte relevante do hipervolume. Sem sementes, o NSGA-II supera o ponderado em n30, n60 e n100 (p < 0,02) e não supera em Montage_100 e Ligo_100 (p ≈ 0,07).
- Tempo por execução: cerca de 140 s (NSGA-II) contra 8 a 23 s (ponderado, mesmo orçamento), de 7 a 17 vezes mais lento. A ordenação por dominância é O(N²) em Python puro.

## Limitações

- Instâncias sintéticas e modelo de energia são próprios deste fork; os resultados não são comparáveis diretamente aos do artigo.
- O HEFT usado como referência é por rank, diferente do HEFT do código dos autores (ordem de IDs).
- Uma tabela VRF e uma configuração de parâmetros por variante (σ, `p_reset`, tamanho do torneio). Sem busca sistemática de hiperparâmetros.
- O tempo até atingir um makespan alvo (comparação principal do artigo contra NGA e TMGA) não foi medido.
- O comparador ponderado do exp. 6 é uma definição própria (5 valores de α, orçamento dividido igualmente).
- Valor de makespan alvo da Tabela VI do artigo (Montage_25: 39,781) maior que o makespan obtido pelo HEFT por rank neste fork (28,16); comparabilidade não verificada.

## Execução

Requisitos: Python 3.9 ou superior com `numpy` e `scipy`. Os comandos partem de `experimentos/`.

```bash
cd experimentos

# Teste rápido (poucos minutos no total)
python3 experimento.py  2000 2
python3 experimento3.py 2000 2
python3 experimento4.py 3000 2
python3 experimento5.py 3000 2
python3 experimento6.py 5000 2
python3 experimento7.py 5000 2

# Reprodução completa (16 núcleos)
python3 experimento.py  10000 20    > resultados/resultado_exp1.txt            # ~2 min
python3 experimento2.py             > resultados/resultado_exp2.txt            # ~5 min, sem argumentos
python3 experimento3.py 100000 20   > resultados/resultado_exp3_100k.txt       # ~27 min
python3 experimento4.py 100000 20   > resultados/resultado_exp4_workflows.txt  # ~13 min
python3 experimento5.py 100000 20   > resultados/resultado_exp5_fenotipo.txt   # ~40 min
python3 experimento6.py 50000 15    > resultados/resultado_exp6_nsga2.txt      # ~12 min
python3 experimento7.py             > resultados/resultado_exp7_ablacao.txt    # ~22 min
```

- Cada script imprime a tabela somente ao final.
- `experimento7.py` lê `exp6_frentes.pkl` gerado por `experimento6.py` com os mesmos argumentos. Execuções com argumentos diferentes dos padrão (50000, 15) gravam arquivos com sufixo `_ORCAMENTO_SEMENTES`.
- Resultados determinísticos: dependem apenas das sementes fixas nos scripts.
- Execução do código dos autores: `cd R2GA && pip install numpy matplotlib && python "illustrative example.py"` (cerca de 2 min). `Appendix 1.py` e `Compare-*.py` executam 9 workflows, 7 algoritmos e 10 repetições (várias horas).
- Slides: `cd experimentos/slides && npm install pptxgenjs@3.12.0 && node build_2va.js && node build_multiobjetivo.js`.

## Operadores implementados em `experimentos/ga_lab.py`

| Categoria | Implementações |
|---|---|
| Sobreviventes | `elite50` (original), `mu+lambda` (steady state), `geracional` com 1 elite |
| Pais | pares vizinhos do ranking (original), torneio de tamanho `k` |
| Cruzamento | 2 pontos (original), uniforme, aritmético, BLX-α |
| Mutação | reset uniforme (original), gaussiana (`mut_gauss`, `mut_gauss_oficial_like`), híbrida (`mut_hibrida`), adaptativa (`mut_adaptativa`), no nível do escalonamento (`mut_fenotipo`) |
| Busca local | `bl` em `cfg`: tentativas de `mut_fenotipo` no melhor indivíduo, contadas no orçamento |
