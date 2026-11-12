// Gera R2GA_multiobjetivo.pptx: do R²GA mono-objetivo ao NSGA-II (Pareto). Arquivo novo.
// Uso: NODE_PATH=<node_modules do pptxgenjs> node build_multiobjetivo.js
const pptxgen = require("pptxgenjs");
const INK = "0B2A3B", TEAL = "2A9D8F", AMBER = "E9A23B", CORAL = "E76F51", LIGHT = "F4F7F6", WHITE = "FFFFFF",
      TEXT = "1F2D36", MUTED = "5B6B73", PALE = "DCE8E5", GREEN = "1E8449";
const HF = "Cambria", BF = "Calibri";
const pres = new pptxgen(); pres.layout = "LAYOUT_16x9";
pres.title = "Do R²GA mono-objetivo ao multiobjetivo (Pareto)"; pres.author = "Computação Evolucionária";
function slide(title, notes) {
  const s = pres.addSlide(); s.background = { color: LIGHT };
  s.addText(title, { x: 0.45, y: 0.2, w: 9.1, h: 0.65, fontFace: HF, fontSize: 24, bold: true, color: INK, margin: 0 });
  if (notes) s.addNotes(notes); return s;
}
const box = (s, x, y, w, h, fill, line) => s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { color: line || fill, width: 1 } });
const txt = (s, t, x, y, w, h, o = {}) => s.addText(t, Object.assign({ x, y, w, h, fontFace: BF, fontSize: 12, color: TEXT, margin: 0, valign: "middle" }, o));

// ---------------------------------------------------------------- 1: slide único
{
  const s = slide("De uma nota só para uma frente de Pareto",
    "Slide único. Analogia: escolher um voo. Soma ponderada obriga a decidir o peso entre preço e tempo antes de ver as opções. Pareto mostra o cardápio de voos que ninguém supera nos dois critérios. À esquerda, o exemplo numérico: A é o mais rápido, B o mais econômico, C é compromisso, D é dominado por C. À direita, o que muda do R²GA para o NSGA-II e o que permanece igual.");
  // gráfico manual: x = makespan 300..500, y = energia 900..2100
  const px = 0.8, py = 1.15, pw = 3.0, ph = 2.7;
  const X = v => px + (v - 300) / 200 * pw, Y = v => py + ph - (v - 900) / 1200 * ph;
  box(s, 0.45, 1.0, 3.95, 3.55, WHITE, PALE);
  s.addShape(pres.shapes.LINE, { x: px, y: py + ph, w: pw, h: 0, line: { color: MUTED, width: 1.25 } });
  s.addShape(pres.shapes.LINE, { x: px, y: py, w: 0, h: ph, line: { color: MUTED, width: 1.25 } });
  txt(s, "makespan (tempo) →", px, py + ph + 0.05, pw, 0.25, { fontSize: 10, color: MUTED, align: "center" });
  txt(s, "energia ↑", 0.47, py - 0.05, 0.9, 0.22, { fontSize: 10, color: MUTED });
  // região dominada por C
  box(s, X(330), Y(2100), X(500) - X(330), Y(1500) - Y(2100), "FBE3DC", "FBE3DC");
  txt(s, "dominada por C", X(380), Y(2060), 1.4, 0.25, { fontSize: 10, italic: true, color: CORAL });
  // escada da frente
  [[325, 1997, 325, 1500], [325, 1500, 330, 1500], [330, 1500, 330, 1013], [330, 1013, 467, 1013]].forEach(([a, b, c, d]) =>
    s.addShape(pres.shapes.LINE, { x: Math.min(X(a), X(c)), y: Math.min(Y(b), Y(d)), w: Math.abs(X(c) - X(a)), h: Math.abs(Y(d) - Y(b)), line: { color: TEAL, width: 2, dashType: "dash" } }));
  const pts = [["A", 325, 1997, TEAL], ["B", 467, 1013, TEAL], ["C", 330, 1500, TEAL], ["D", 400, 1600, CORAL]];
  pts.forEach(([n, mx, en, col]) => {
    s.addShape(pres.shapes.OVAL, { x: X(mx) - 0.13, y: Y(en) - 0.13, w: 0.26, h: 0.26, fill: { color: col }, line: { color: WHITE, width: 1.5 } });
    txt(s, n, X(mx) + 0.15, Y(en) - 0.2, 0.3, 0.25, { bold: true, fontSize: 13, color: col });
  });
  txt(s, "A: mais rápida · B: mais econômica · C: meio-termo · D: perde para C nos dois", 0.55, 4.1, 3.75, 0.4, { fontSize: 10, color: MUTED, align: "center" });
  // tabela mono x multi
  const H = (t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: INK }, align: "center", valign: "middle", fontFace: BF, fontSize: 11 } });
  const C = (t, o = {}) => ({ text: t, options: Object.assign({ color: TEXT, fontFace: BF, fontSize: 10.5, valign: "middle" }, o) });
  const rows = [
    [H("O que muda"), H("R²GA (mono)"), H("NSGA-II (Pareto)")],
    [C("Aptidão", { bold: true }), C("1 número"), C("2 números")],
    [C("Cromossomo", { bold: true }), C("2n genes"), C("3n genes (+ nível VRF)")],
    [C("Quem é melhor?", { bold: true }), C("o menor número"), C("quem ninguém domina")],
    [C("Elite", { bold: true }), C("50% melhores"), C("rank + espaço livre")],
    [C("Pais", { bold: true }), C("vizinhos do ranking"), C("torneio binário")],
    [C("Resposta", { bold: true }), C("1 escalonamento"), C("vários compromissos")],
  ];
  s.addTable(rows, { x: 4.6, y: 1.0, w: 4.95, colW: [1.3, 1.6, 2.05], rowH: 0.38, border: { type: "solid", pt: 0.5, color: PALE }, fill: { color: WHITE } });
  box(s, 4.6, 3.78, 4.95, 0.77, "E4F3F0", "E4F3F0");
  txt(s, "Mantido do R²GA: decodificação, EST/EFT, cruzamento de 2 pontos e mutação por reset.", 4.7, 3.78, 4.75, 0.77, { fontSize: 11.5, color: INK });
  // frase de efeito
  box(s, 0.45, 4.7, 9.1, 0.72, "FCEFD9", "FCEFD9");
  txt(s, [{ text: "Soma ponderada: ", options: { bold: true } }, { text: "escolhe o peso antes de ver as opções.   " }, { text: "Pareto: ", options: { bold: true } }, { text: "recebe o cardápio de voos e escolhe depois." }], 0.6, 4.7, 8.8, 0.72, { fontSize: 14, color: INK, align: "center" });
}

// ---------------------------------------------------------------- 2: laço em 4 passos
{
  const s = slide("O laço do NSGA-II em 4 passos",
    "Cada passo tem uma analogia. Ranquear: camarotes, rank 0 é o VIP que ninguém supera. Espaçar: quem está sozinho na frente é mais valioso, para a frente não amontoar. Torneio: sorteia dois, ganha o de menor rank; empate vai para o mais isolado. Sobreviver: pais e filhos juntos (2N), fica N pela mesma ordem. Resultado final: soluções não dominadas entre todos os pontos avaliados.");
  const steps = [
    ["1", "Ranquear", "Camarotes de dominância", "Rank 0: ninguém domina. Rank 1: só o rank 0 domina. Rank 2: e assim por diante.", "ordenar_nd"],
    ["2", "Espaçar", "Quem está sozinho vale mais", "Distância de aglomeração: espaço vazio entre vizinhos na frente. Pontas da frente são sempre mantidas.", "crowding"],
    ["3", "Torneio", "Sorteia dois, vence um", "Menor rank vence. Empate: o mais isolado vence. Os vencedores viram pais (cruzamento + mutação).", "torneio binário"],
    ["4", "Sobreviver", "Pais + filhos: 2N entram, N ficam", "Ordena por (rank, espaço livre) e corta em N. A melhor frente atual nunca é descartada.", "μ+λ"],
  ];
  steps.forEach((st, i) => {
    const x = 0.45 + (i % 2) * 4.62, y = 1.05 + Math.floor(i / 2) * 1.95;
    box(s, x, y, 4.48, 1.8, WHITE, PALE); box(s, x, y, 0.09, 1.8, i % 2 ? AMBER : TEAL);
    s.addShape(pres.shapes.OVAL, { x: x + 0.25, y: y + 0.15, w: 0.5, h: 0.5, fill: { color: INK }, line: { color: INK } });
    txt(s, st[0], x + 0.25, y + 0.15, 0.5, 0.5, { bold: true, fontSize: 16, color: WHITE, align: "center" });
    txt(s, st[1], x + 0.9, y + 0.12, 2.4, 0.32, { fontFace: HF, fontSize: 16, bold: true, color: INK });
    txt(s, st[2], x + 0.9, y + 0.44, 3.4, 0.28, { fontSize: 12, italic: true, color: CORAL });
    txt(s, st[3], x + 0.25, y + 0.82, 4.05, 0.62, { fontSize: 11.5, valign: "top" });
    txt(s, st[4], x + 0.25, y + 1.45, 4.05, 0.28, { fontSize: 10.5, color: MUTED, fontFace: "Consolas" });
  });
  box(s, 0.45, 4.98, 9.1, 0.5, "E4F3F0", "E4F3F0");
  txt(s, "Saída: soluções não dominadas entre todos os pontos avaliados (a frente de Pareto).", 0.6, 4.98, 8.8, 0.5, { fontSize: 13, bold: true, color: INK, align: "center" });
}

// ---------------------------------------------------------------- 3: placar e cuidados
{
  const s = slide("Placar e letras miúdas",
    "Hipervolume: área do plano makespan por energia coberta pela frente, maior é melhor. NSGA-II vence nas 5 instâncias com p menor que 0,0001. Cuidados: as sementes HEFT respondem por parte do ganho; sem sementes, o NSGA-II não vence nos workflows reais; é de 7 a 17 vezes mais lento; modelo de energia e instâncias sintéticas são próprios.");
  s.addChart(pres.charts.BAR, [
    { name: "NSGA-II", labels: ["n30", "n60", "n100", "Montage_100", "Ligo_100"], values: [0.766, 0.648, 0.643, 0.616, 0.520] },
    { name: "R²GA ponderado (5 α)", labels: ["n30", "n60", "n100", "Montage_100", "Ligo_100"], values: [0.710, 0.550, 0.530, 0.511, 0.412] }],
    { x: 0.45, y: 1.0, w: 5.6, h: 4.0, barDir: "col", chartColors: [TEAL, AMBER], catAxisLabelFontSize: 10, valAxisLabelFontSize: 10,
      valAxisMinVal: 0, valAxisMaxVal: 0.9, showValue: true, dataLabelFontSize: 9, dataLabelFormatCode: "0.00", showLegend: true, legendPos: "b", legendFontSize: 10,
      showTitle: true, title: "Hipervolume (maior é melhor)", titleFontSize: 12, valGridLine: { color: "E2E8E6", size: 0.5 } });
  const cards = [
    ["Vence em 5 de 5", "p < 0,0001, mesmo orçamento de avaliações.", GREEN],
    ["Parte do mérito é semente", "Sem sementes HEFT, empata ou perde nos workflows reais.", CORAL],
    ["Preço: tempo", "De 7 a 17 vezes mais lento por execução (ordenação O(N²)).", CORAL],
    ["Modelo próprio", "Modelo de energia e DAGs sintéticos próprios; 1 tabela VRF testada.", AMBER],
  ];
  cards.forEach((c, i) => {
    const y = 1.0 + i * 1.02;
    box(s, 6.25, y, 3.3, 0.92, WHITE, PALE); box(s, 6.25, y, 0.08, 0.92, c[2]);
    txt(s, c[0], 6.45, y + 0.06, 3.0, 0.3, { fontFace: HF, fontSize: 13, bold: true, color: INK });
    txt(s, c[1], 6.45, y + 0.38, 3.0, 0.5, { fontSize: 11, valign: "top" });
  });
  txt(s, "Hipervolume: área do plano makespan × energia coberta pela frente.", 0.45, 5.1, 9.1, 0.3, { fontSize: 10.5, italic: true, color: MUTED });
}
pres.writeFile({ fileName: __dirname + "/R2GA_multiobjetivo.pptx" }).then(f => console.log("ok", f));
