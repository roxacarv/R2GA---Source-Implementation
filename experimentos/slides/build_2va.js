// Gera R2GA_2VA_experimentos.pptx (arquivo NOVO; não mexe em Analise/slides/*).
// Uso: NODE_PATH=<pasta com node_modules do pptxgenjs> node build_2va.js
const pptxgen = require("pptxgenjs");
const INK = "0B2A3B", TEAL = "2A9D8F", AMBER = "E9A23B", CORAL = "E76F51", LIGHT = "F4F7F6", WHITE = "FFFFFF",
      TEXT = "1F2D36", MUTED = "5B6B73", GREEN = "1E8449", RED = "C0392B", PALE = "DCE8E5";
const HF = "Cambria", BF = "Calibri";
const pres = new pptxgen(); pres.layout = "LAYOUT_16x9";
pres.title = "R²GA - 2ª VA: experimentos de melhoria"; pres.author = "Computação Evolucionária";

function slide(title, notes, dark) {
  const s = pres.addSlide(); s.background = { color: dark ? INK : LIGHT };
  if (title) s.addText(title, { x: 0.45, y: 0.22, w: 9.1, h: 0.7, fontFace: HF, fontSize: 24, bold: true, color: dark ? WHITE : INK, margin: 0 });
  if (notes) s.addNotes(notes);
  return s;
}
const H = (t, o = {}) => ({ text: t, options: Object.assign({ bold: true, color: WHITE, fill: { color: INK }, align: "center", valign: "middle", fontFace: BF, fontSize: 11 }, o) });
const C = (t, o = {}) => ({ text: String(t), options: Object.assign({ color: TEXT, fontFace: BF, fontSize: 11, valign: "middle" }, o) });
function note(s, x, y, w, h, txt, fill) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: fill || WHITE }, line: { color: PALE, width: 1 } });
  s.addText(txt, { x: x + 0.12, y, w: w - 0.24, h, fontFace: BF, fontSize: 12, color: TEXT, valign: "middle", margin: 0 });
}

// 1 ---------------------------------------------------------------- visão geral (o "slide único")
{
  const s = slide("2ª VA - 7 experimentos para melhorar o R²GA",
    "Visão geral. Pergunta do professor: dá para melhorar o R²GA trocando elitismo de 50%, mutação, cruzamento e seleção? Fizemos 7 experimentos. Os 5 primeiros mexem nos operadores do GA mono-objetivo e não superam o original. O 6 e o 7 passam para multiobjetivo (makespan × energia) e aí há ganho claro.");
  const rows = [
    [H("#"), H("O que foi testado"), H("Condições"), H("Resultado")],
    [C("1"), C("μ+λ (steady state), torneio, mutação gaussiana, cruzamentos aritmético/BLX/uniforme"), C("3 DAGs, 10 mil aval., 20 sementes"), C("Exploratório; depois corrigido pelo exp. 2")],
    [C("2"), C("Ajuste de σ, mutação híbrida (reset + gaussiana), com teste estatístico"), C("6 DAGs, 10 mil aval., 30 sementes"), C("Gaussiana pura é pior; híbrida ganha pouco (+0,1 p.p.)")],
    [C("3"), C("Mesmas variantes com orçamento próximo do oficial"), C("6 DAGs, 100 mil aval., 20 sementes"), C("A vantagem some: baseline 7,51% × melhor variante 7,53%")],
    [C("4"), C("Variantes nos workflows reais do artigo (Montage, Epigenomics, Ligo)"), C("6 workflows, 100 mil aval."), C("Todas dentro de ±0,1 p.p. do baseline")],
    [C("5"), C("Mutação no nível do escalonamento + busca local (memético)"), C("9 instâncias, 100 mil aval."), C("Iguais ou piores (baseline 5,28% × 4,57–5,11%)")],
    [C("6"), C("NSGA-II × R²GA de soma ponderada (makespan × energia)"), C("5 instâncias, 50 mil aval., 15 sementes"), C("NSGA-II vence 5/5 em hipervolume (p<0,0001)", { bold: true, color: GREEN })],
    [C("7"), C("Ablação: mais α, 5× orçamento, sem sementes HEFT, tempo"), C("idem exp. 6"), C("Vitória se mantém em 4/5, mas ~7–17× mais lento")],
  ];
  s.addTable(rows, { x: 0.45, y: 1.05, w: 9.1, colW: [0.4, 3.9, 2.3, 2.5], rowH: 0.49, border: { type: "solid", pt: 0.5, color: PALE }, fill: { color: WHITE } });
  s.addText("Ganhos são em ganho % sobre o HEFT (mono-objetivo) e hipervolume (multiobjetivo). Instâncias: DAGs sintéticos meus + workflows XML do artigo.", { x: 0.45, y: 5.27, w: 9.1, h: 0.3, fontFace: BF, fontSize: 10.5, italic: true, color: MUTED, margin: 0 });
}

// 2 ---------------------------------------------------------------- método
{
  const s = slide("Como comparamos (para ser justo)",
    "Metodologia. Mesmo orçamento de avaliações da função de aptidão para todos, várias sementes, teste de Mann-Whitney contra o baseline. As instâncias sintéticas são geradas por mim; os workflows são os XMLs do artigo lidos como o código oficial lê.");
  const items = [
    ["Baseline", "R²GA oficial: elite 50%, pais = vizinhos do ranking, cruzamento de 2 pontos, mutação reset uniforme em 1 gene de tarefa + 1 de unidade, semente HEFT."],
    ["Orçamento", "Conta avaliações do makespan (não gerações). 10 mil = rápido; 100 mil ≈ perto do oficial (~150 mil)."],
    ["Instâncias", "DAGs aleatórios (30/60/100 tarefas, 4–8 unidades) + workflows Montage, Epigenomics e Ligo (6 unidades)."],
    ["Estatística", "20–30 sementes por célula; Mann-Whitney contra o baseline (p<0,05). Mono-objetivo: ganho % sobre o HEFT. Multiobjetivo: hipervolume."],
    ["Limites", "Instâncias e modelo de energia são meus; poucos valores de parâmetros por variante; sem busca sistemática de hiperparâmetros."],
  ];
  items.forEach((it, i) => {
    const y = 1.1 + i * 0.84;
    s.addShape(pres.shapes.RECTANGLE, { x: 0.45, y, w: 1.8, h: 0.72, fill: { color: i === 4 ? AMBER : TEAL }, line: { color: i === 4 ? AMBER : TEAL } });
    s.addText(it[0], { x: 0.45, y, w: 1.8, h: 0.72, fontFace: HF, fontSize: 15, bold: true, color: WHITE, align: "center", valign: "middle", margin: 0 });
    note(s, 2.3, y, 7.25, 0.72, it[1]);
  });
}

// 3 ---------------------------------------------------------------- achados no código
{
  const s = slide("O que o código oficial realmente faz",
    "Achados de leitura de código. Marcamos [C] para código oficial e [L] para leitura minha. A mutação não é gaussiana: é reset uniforme. As taxas efetivas de cruzamento e mutação são 1,0. No DVFS o tempo não é esticado pelo nível de tensão/frequência, mas a energia supõe que é.");
  const cards = [
    ["Mutação NÃO é gaussiana [C]", "geneticscheduler.py: p[pos1] = random.random(); p[pos2] = random.random(). Reset uniforme em 1 gene de tarefa + 1 de unidade, em todo filho (taxa efetiva 1,0)."],
    ["Elitismo 50% [C]", "População 500, 300 gerações, 250 elites; pais = pares vizinhos do ranking; nova população = elites + filhos mutados. Artigo não dá esses números."],
    ["DVFS sem conflito real [C][L]", "finish_time = start + computation_time[processor]: o nível VRF não alonga a tarefa, mas a energia assume que sim. Energia ∝ V² → menor nível sempre vence. Corrigi no meu modelo."],
    ["Fitness do DVFS [C]", "0,9·makespan + 0,1·energia, sem normalizar (unidades diferentes), sem Pareto. Isso motiva a alteração multiobjetivo."],
  ];
  cards.forEach((c, i) => {
    const x = 0.45 + (i % 2) * 4.62, y = 1.1 + Math.floor(i / 2) * 2.05;
    s.addShape(pres.shapes.RECTANGLE, { x, y, w: 4.48, h: 1.9, fill: { color: WHITE }, line: { color: PALE, width: 1 } });
    s.addShape(pres.shapes.RECTANGLE, { x, y, w: 0.08, h: 1.9, fill: { color: i === 2 ? CORAL : TEAL }, line: { color: i === 2 ? CORAL : TEAL } });
    s.addText(c[0], { x: x + 0.25, y: y + 0.1, w: 4.1, h: 0.4, fontFace: HF, fontSize: 14, bold: true, color: INK, margin: 0 });
    s.addText(c[1], { x: x + 0.25, y: y + 0.52, w: 4.1, h: 1.3, fontFace: BF, fontSize: 12, color: TEXT, valign: "top", margin: 0 });
  });
}

// 4 ---------------------------------------------------------------- exp 1-3
{
  const s = slide("Exp. 1–3: operadores - o ganho depende do orçamento",
    "Com 10 mil avaliações a mutação híbrida e a combinação μ+λ+torneio+híbrida ganharam um pouco nas instâncias grandes. Com 100 mil avaliações o efeito inverteu: o baseline ficou melhor ou empatado. A mesma variante S2 passou de 5,61% (melhor que o baseline 5,41%) a 7,10% (pior que 7,51%). Moral: mais exploração ajuda cedo e atrapalha depois. Gaussiana pura é pior; cruzamentos que misturam reais pioram porque cada gene é uma escolha discreta.");
  s.addChart(pres.charts.BAR, [{ name: "Ganho médio sobre o HEFT (%)", labels: ["Baseline", "μ+λ", "μ+λ+torneio+adapt.", "Adaptativa", "Híbrida 80% reset", "Híbrida σ=0,3", "μ+λ+torneio+híbrida", "Híbrida 50%", "Híbrida 20%", "Gaussiana σ=0,2"],
    values: [7.51, 7.53, 7.44, 7.27, 7.22, 7.12, 7.10, 6.86, 6.77, 6.67] }],
    { x: 0.45, y: 1.0, w: 5.6, h: 4.2, barDir: "bar", chartColors: [TEAL], catAxisLabelFontSize: 10, valAxisLabelFontSize: 10, catAxisOrientation: "maxMin",
      valAxisMinVal: 6, valAxisMaxVal: 8, showValue: true, dataLabelFontSize: 10, dataLabelFormatCode: "0.00", showLegend: false,
      showTitle: true, title: "Exp. 3 - 100 mil avaliações", titleFontSize: 12, valGridLine: { color: "E2E8E6", size: 0.5 } });
  note(s, 6.25, 1.0, 3.3, 1.3, "Exp. 2 (10 mil aval.): μ+λ+torneio+híbrida 5,61% > baseline 5,41%.", WHITE);
  note(s, 6.25, 2.4, 3.3, 1.3, "Exp. 3 (100 mil aval.): a mesma variante cai para 7,10% < 7,51%.", WHITE);
  note(s, 6.25, 3.8, 3.3, 1.4, "Leitura: mais exploração ajuda cedo e atrapalha depois; o elitismo 50% + reset é robusto.", "FCEFD9");
}

// 5 ---------------------------------------------------------------- exp 4-5
{
  const s = slide("Exp. 4–5: workflows reais e operadores 'inteligentes'",
    "Experimento 4: nos workflows reais do artigo o R²GA quase não melhora o HEFT por rank (0,1% a 0,6% em 3 dos 6) e nenhuma variante muda isso. Experimento 5: mutação no nível do escalonamento (decodifica, move tarefa de unidade ou troca vizinhas, recodifica) e busca local de 20 tentativas por geração no melhor indivíduo. Ambas ficam iguais ou piores. Hipótese minha, não testada: perdem diversidade e gastam avaliações.");
  s.addChart(pres.charts.BAR, [{ name: "Ganho médio sobre o HEFT (%)", labels: ["Baseline", "μ+λ + F2", "F2 + busca local", "50% reset + 50% escalonamento", "Baseline + busca local", "Mutação escalonamento (pura)"],
    values: [5.28, 5.11, 4.98, 4.95, 4.89, 4.57] }],
    { x: 0.45, y: 1.0, w: 5.6, h: 3.4, barDir: "bar", chartColors: [CORAL], catAxisLabelFontSize: 10, valAxisLabelFontSize: 10, catAxisOrientation: "maxMin",
      valAxisMinVal: 4, valAxisMaxVal: 5.6, showValue: true, dataLabelFontSize: 10, dataLabelFormatCode: "0.00", showLegend: false,
      showTitle: true, title: "Exp. 5 - 9 instâncias, 100 mil aval.", titleFontSize: 12, valGridLine: { color: "E2E8E6", size: 0.5 } });
  note(s, 6.25, 1.0, 3.3, 1.7, "Exp. 4 (workflows do artigo): baseline 2,74%; variantes entre 2,67% e 2,76%. Montage/Epigenomics/Ligo de 100 tarefas: só 0,1–0,6% sobre o HEFT.", WHITE);
  note(s, 6.25, 2.8, 3.3, 1.6, "Exp. 5: várias variantes são significativamente piores em 3–5 das 9 instâncias; uma única ganha (+0,06 p.p. em Montage_100).", WHITE);
  note(s, 0.45, 4.55, 9.1, 0.75, "Conclusão do bloco mono-objetivo: nenhuma de ~20 variantes de seleção, cruzamento e mutação superou o R²GA original com orçamento próximo do oficial.", "FCEFD9");
}

// 6 ---------------------------------------------------------------- exp 6
{
  const s = slide("Exp. 6: NSGA-II × R²GA ponderado (makespan × energia)",
    "Alteração proposta para a 2ª VA: trocar a soma ponderada (alfa fixo, uma solução por execução) por otimização multiobjetivo com Pareto. Implementei NSGA-II: torneio por rank e crowding, sobreviventes mu+lambda, cruzamento de 2 pontos nos 3 blocos do cromossomo (tarefa, unidade, nível VRF). O comparador é o R²GA com 5 valores de alfa, mesmo orçamento total. Métrica: hipervolume normalizado. NSGA-II vence nas 5 instâncias com p<0,0001, e a frente tem de 55 a 187 pontos contra 38 a 74.");
  s.addChart(pres.charts.BAR, [
    { name: "NSGA-II", labels: ["n30", "n60", "n100", "Montage_100", "Ligo_100"], values: [0.766, 0.648, 0.643, 0.616, 0.520] },
    { name: "R²GA ponderado (5 α)", labels: ["n30", "n60", "n100", "Montage_100", "Ligo_100"], values: [0.710, 0.550, 0.530, 0.511, 0.412] }],
    { x: 0.45, y: 1.0, w: 5.9, h: 4.2, barDir: "col", chartColors: [TEAL, AMBER], catAxisLabelFontSize: 10, valAxisLabelFontSize: 10,
      valAxisMinVal: 0, valAxisMaxVal: 0.9, showValue: true, dataLabelFontSize: 9, dataLabelFormatCode: "0.00", showLegend: true, legendPos: "b", legendFontSize: 10,
      showTitle: true, title: "Hipervolume (maior é melhor)", titleFontSize: 12, valGridLine: { color: "E2E8E6", size: 0.5 } });
  note(s, 6.55, 1.0, 3.0, 1.3, "p<0,0001 nas 5 instâncias (Mann-Whitney, 15 sementes).", WHITE);
  note(s, 6.55, 2.4, 3.0, 1.3, "Frentes de 55–187 pontos (NSGA-II) contra 38–74 (ponderado).", WHITE);
  note(s, 6.55, 3.8, 3.0, 1.4, "Soma ponderada dá 1 ponto por α e converge; NSGA-II mantém a população espalhada na frente.", "FCEFD9");
}

// 7 ---------------------------------------------------------------- exp 7
{
  const s = slide("Exp. 7: ablação - o que sustenta o ganho?",
    "Ablação do experimento 6. O NSGA-II continua melhor que todas as versões do ponderado em 4 de 5 instâncias, mesmo com 5 vezes o orçamento. Mas as sementes HEFT explicam grande parte do ganho absoluto: sem elas o NSGA-II cai de 0,766 para 0,636 em n30. Sem sementes em ambos, o NSGA-II ainda ganha nos DAGs sintéticos, mas perde ou empata nos workflows reais. E é de 7 a 17 vezes mais lento por causa da ordenação por dominância em Python.");
  const rows = [
    [H("Variante"), H("n30"), H("n60"), H("n100"), H("Montage"), H("Ligo")],
    [C("NSGA-II (exp. 6)", { bold: true }), C("0,766", { align: "center" }), C("0,648", { align: "center" }), C("0,643", { align: "center" }), C("0,616", { align: "center" }), C("0,520", { align: "center" })],
    [C("Ponderado 5 α"), ...["0,710", "0,550", "0,530", "0,511", "0,412"].map(v => C(v, { align: "center" }))],
    [C("Ponderado 10 α"), ...["0,677", "0,569", "0,546", "0,527", "0,432"].map(v => C(v, { align: "center" }))],
    [C("Ponderado 20 α"), ...["0,632", "0,550", "0,543", "0,549", "0,448"].map(v => C(v, { align: "center" }))],
    [C("Ponderado 5 α, 5× orçamento"), ...["0,774", "0,600", "0,590", "0,520", "0,414"].map(v => C(v, { align: "center" }))],
    [C("NSGA-II sem sementes HEFT"), ...["0,636", "0,465", "0,498", "0,419", "0,382"].map(v => C(v, { align: "center" }))],
    [C("Ponderado 5 α sem sementes"), ...["0,597", "0,405", "0,387", "0,443", "0,402"].map(v => C(v, { align: "center" }))],
  ];
  s.addTable(rows, { x: 0.45, y: 1.0, w: 5.9, colW: [2.15, 0.75, 0.75, 0.75, 0.8, 0.7], rowH: 0.42, border: { type: "solid", pt: 0.5, color: PALE }, fill: { color: WHITE } });
  note(s, 6.55, 1.0, 3.0, 1.15, "NSGA-II segue melhor em 4/5 instâncias, mesmo contra 5× o orçamento (n30 empata).", WHITE);
  note(s, 6.55, 2.25, 3.0, 1.3, "Sementes HEFT explicam boa parte: sem elas o NSGA-II cai 0,766→0,636 (n30).", "FCEFD9");
  note(s, 6.55, 3.65, 3.0, 1.15, "Sem sementes, perde/empata nos workflows reais (p≈0,07).", "FCEFD9");
  note(s, 0.45, 4.55, 9.1, 0.65, "Custo: NSGA-II ≈ 140 s por execução × 8–23 s do ponderado com o mesmo orçamento (7–17× mais lento, ordenação O(N²) em Python).", WHITE);
}

// 8 ---------------------------------------------------------------- conclusões
{
  const s = slide("Conclusões e próximos passos",
    "Conclusões honestas. Nos operadores do mono-objetivo, o R²GA original é difícil de bater: resultado negativo bem testado. A alteração que entrega algo novo é passar a Pareto com NSGA-II, que dá uma frente de compromissos em vez de um ponto, com ressalvas de sementes, instância e custo de tempo. Próximos passos: validar com outra tabela VRF, otimizar o NSGA-II, medir tempo até atingir um alvo.", true);
  const l = [
    ["O que se sustenta", ["R²GA original (elite 50% + reset + 2 pontos) não foi superado por ~20 variantes em 100 mil aval.", "NSGA-II dá frentes maiores e melhor hipervolume que a soma ponderada em 5/5 instâncias."]],
    ["O que limita", ["Instâncias sintéticas e modelo de energia são meus.", "Sementes HEFT explicam boa parte do ganho; sem elas, nos workflows reais, NSGA-II não vence.", "NSGA-II é 7–17× mais lento por execução."]],
    ["Próximos passos", ["Outra tabela VRF e outros modelos de energia.", "Otimizar a ordenação por dominância (numpy).", "Medir tempo até atingir um alvo (onde o artigo defende o R²GA)."]],
  ];
  l.forEach((b, i) => {
    const x = 0.45 + i * 3.08;
    s.addShape(pres.shapes.RECTANGLE, { x, y: 1.1, w: 2.95, h: 3.9, fill: { color: "12394F" }, line: { color: "1D4F68" } });
    s.addText(b[0], { x: x + 0.18, y: 1.2, w: 2.6, h: 0.45, fontFace: HF, fontSize: 16, bold: true, color: AMBER, margin: 0 });
    s.addText(b[1].map((t, k) => ({ text: t, options: { bullet: true, breakLine: k < b[1].length - 1 } })), { x: x + 0.18, y: 1.75, w: 2.6, h: 3.1, fontFace: BF, fontSize: 12.5, color: WHITE, valign: "top", paraSpaceAfter: 8, margin: 0 });
  });
}
pres.writeFile({ fileName: __dirname + "/R2GA_2VA_experimentos.pptx" }).then(f => console.log("ok", f));
