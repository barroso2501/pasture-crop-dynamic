/**
 * 21a_sample_example_trajectories_v1.js
 *
 * O que faz: sorteia ao acaso pixels reais do domínio canônico para ilustrar,
 * na página narrativa, quatro tipos de trajetória anual (1985–2020):
 *   1 = pastagem desde 1985 que vira lavoura temporária      (PAS → TMP)
 *   2 = nativa que vira pastagem e depois lavoura             (NAT → PAS → TMP)
 *   3 = pastagem → lavoura → pastagem → lavoura (reentrada)   (PAS → TMP → PAS → TMP)
 *   4 = pastagem nas duas pontas, lavoura no meio             (PAS → TMP → PAS)
 *
 * Regras (didáticas; NÃO substituem o algoritmo canônico de episódios):
 *   - classes agrupadas como em config/constants.js (NAT, PAS, TMP, OAG, OUT, WATER);
 *   - o tipo é definido só pela sequência 1985–2020; 2021–2025 é exibido como
 *     extensão diagnóstica, sem condição;
 *   - cada fase dura pelo menos 2 anos seguidos (evita "piscadas" de 1 ano,
 *     que costumam ser instabilidade de classificação);
 *   - o pixel precisa ter classe válida (não "sem dado") em todos os anos 1985–2025.
 *
 * Sorteio (reprodutível, semente fixa):
 *   1) sorteia 400 células do domínio canônico (24.889 hexágonos);
 *   2) dentro delas, sorteia até 25 pixels de cada tipo (amostragem estratificada);
 *   3) cada pixel recebe um número aleatório "sorteio"; na página entra, de cada
 *      tipo, o pixel com o menor "sorteio". Todos os candidatos são exportados,
 *      para a escolha poder ser auditada.
 *
 * Como usar: cole no Code Editor, clique em Run, confira o console e depois
 * rode a tarefa "trajetorias_exemplo_v1" na aba Tasks. O CSV vai para a pasta
 * GEE_exports do Drive; anexe-o na conversa.
 */

// --- Constantes copiadas de config/constants.js (commit 97e2fbb) -------------
var COVERAGE_ASSET = 'projects/mapbiomas-public/assets/brazil/lulc/collection11/' +
  'mapbiomas_brazil_collection11_coverage_v3';
var GRID_ASSET = 'projects/ee-barroso2501/assets/grade_hex_CeAmz_canonical_c11_v3';
var CLASS_CODES = {
  NAT: [1, 3, 4, 5, 6, 7, 10, 11, 12, 13, 29, 32, 49, 50, 84],
  PAS: [15],
  TMP: [19, 20, 39, 40, 41, 62],
  OAG: [9, 21, 35, 36, 46, 47, 48],
  OUT: [22, 23, 24, 25, 30, 75, 91],
  WATER: [26, 31, 33]
};
var INTERNAL = {NAT: 1, PAS: 2, TMP: 3, OAG: 4, OUT: 5, WATER: 6}; // 0 = sem dado / não previsto
var FIRST = 1985, MAIN_LAST = 2020, LAST = 2025;
var SEED = 2026, N_CELLS = 400, N_PER_TYPE = 25;

// --- 1. Reclassifica a série anual em grupos ---------------------------------
var from = [], to = [];
Object.keys(CLASS_CODES).forEach(function (g) {
  CLASS_CODES[g].forEach(function (c) { from.push(c); to.push(INTERNAL[g]); });
});
var cov = ee.Image(COVERAGE_ASSET);
var years = [];
for (var y = FIRST; y <= LAST; y++) years.push(y);

// g<ano> = grupo interno; c<ano> = código MapBiomas original (proveniência)
var grp = ee.Image.cat(years.map(function (yy) {
  return cov.select('classification_' + yy).remap(from, to, 0).rename('g' + yy);
}));
var raw = ee.Image.cat(years.map(function (yy) {
  return cov.select('classification_' + yy).rename('c' + yy);
}));
var G = function (yy) { return grp.select('g' + yy); };

// --- 2. Medidas da sequência 1985–2020 ---------------------------------------
// chg[yy] = 1 quando o grupo de yy difere do de yy-1
var chg = {};
for (var y2 = FIRST + 1; y2 <= MAIN_LAST; y2++) chg[y2] = G(y2).neq(G(y2 - 1));

var nChg = ee.Image(0);
for (var y3 = FIRST + 1; y3 <= MAIN_LAST; y3++) nChg = nChg.add(chg[y3]);

// fase de 1 ano: mudança em yy e de novo em yy+1; também na primeira e na última fase
var curtas = chg[FIRST + 1].add(chg[MAIN_LAST]);
for (var y4 = FIRST + 1; y4 < MAIN_LAST; y4++) curtas = curtas.add(chg[y4].and(chg[y4 + 1]));
var fasesOk = curtas.eq(0);

// anos (1985–2020) em que o pixel é só pastagem ou lavoura; e se foi pastagem alguma vez
var soPT = ee.Image(0), algumaPAS = ee.Image(0);
for (var y5 = FIRST; y5 <= MAIN_LAST; y5++) {
  soPT = soPT.add(G(y5).eq(INTERNAL.PAS).or(G(y5).eq(INTERNAL.TMP)));
  algumaPAS = algumaPAS.or(G(y5).eq(INTERNAL.PAS));
}
var nAnosMain = MAIN_LAST - FIRST + 1; // 36

// pixel com classe válida em todos os 41 anos
var valido = ee.Image(1);
years.forEach(function (yy) { valido = valido.and(G(yy).neq(0)); });

var g85 = G(FIRST), g20 = G(MAIN_LAST);
var t1 = g85.eq(INTERNAL.PAS).and(g20.eq(INTERNAL.TMP)).and(nChg.eq(1));
var t2 = g85.eq(INTERNAL.NAT).and(g20.eq(INTERNAL.TMP)).and(nChg.eq(2)).and(algumaPAS);
var t3 = g85.eq(INTERNAL.PAS).and(g20.eq(INTERNAL.TMP)).and(nChg.eq(3)).and(soPT.eq(nAnosMain));
var t4 = g85.eq(INTERNAL.PAS).and(g20.eq(INTERNAL.PAS)).and(nChg.eq(2)).and(soPT.eq(nAnosMain));

var tipo = t1.multiply(1).add(t2.multiply(2)).add(t3.multiply(3)).add(t4.multiply(4))
  .rename('tipo').toByte();
tipo = tipo.updateMask(tipo.gt(0).and(fasesOk).and(valido));

// --- 3. Sorteio das células e dos pixels -------------------------------------
var grid = ee.FeatureCollection(GRID_ASSET);
print('Células no domínio (esperado 24889):', grid.size());
var cells = grid.randomColumn('r_cell', SEED).sort('r_cell').limit(N_CELLS);

// cell_id de cada pixel, para saber de qual hexágono veio
var cellImg = ee.Image().int().paint(cells, 'cell_id').rename('cell_id');

var amostra = tipo.addBands(cellImg).addBands(grp).addBands(raw).stratifiedSample({
  numPoints: N_PER_TYPE,
  classBand: 'tipo',
  region: cells.geometry(),
  projection: cov.projection(),   // grade nativa da Coleção 11 (~30 m)
  seed: SEED,
  geometries: true,
  dropNulls: true,
  tileScale: 8
});

// número de sorteio por pixel e coordenadas explícitas
amostra = amostra.randomColumn('sorteio', SEED).map(function (f) {
  var c = f.geometry().coordinates();
  return f.set({lon: c.get(0), lat: c.get(1)});
});

print('Candidatos por tipo (até ' + N_PER_TYPE + ' cada):', amostra.aggregate_histogram('tipo'));
print('Exemplo de candidato:', amostra.first());

// --- 4. Exporta todos os candidatos ------------------------------------------
var colunas = ['tipo', 'sorteio', 'cell_id', 'lon', 'lat']
  .concat(years.map(function (yy) { return 'g' + yy; }))
  .concat(years.map(function (yy) { return 'c' + yy; }));

Export.table.toDrive({
  collection: amostra,
  description: 'trajetorias_exemplo_v1',
  folder: 'GEE_exports',
  fileNamePrefix: 'trajetorias_exemplo_v1',
  fileFormat: 'CSV',
  selectors: colunas
});
