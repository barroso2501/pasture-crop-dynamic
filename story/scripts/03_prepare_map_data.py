# Prepara os arquivos do mapa da página narrativa.
# Uso (na raiz do repositório):
#   python3 -I story/scripts/03_prepare_map_data.py <canonical_spatial_grid_input_v1.geojson> story/data/mapa_celulas_intervalos_v1.csv.gz story/site
# Saídas: geo.json (geometria compacta + linha de divisa entre biomas) e valores.json (fluxos por célula).
import sys, json, base64, hashlib, math
import numpy as np, pandas as pd
from collections import defaultdict

grade, tab, out = sys.argv[1:4]
g = json.load(open(grade))
d = pd.read_csv(tab)
biomas = d.drop_duplicates('cell_id').set_index('cell_id').primary_biome

feats = sorted(g['features'], key=lambda f: f['properties']['cell_id'])
ids = [f['properties']['cell_id'] for f in feats]
assert len(ids) == 24889 and set(ids) == set(biomas.index)

def cantos(anel):
    # remove o ponto de fechamento e vértices colineares (hexágonos partidos em 10 pontos)
    p = np.array(anel[:-1]); n = len(p); keep = []
    for i in range(n):
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]
        u, v = b - a, c - b  # mantém o vértice só se a direção muda mais de 10 graus
        cosang = (u @ v) / (np.linalg.norm(u) * np.linalg.norm(v))
        if cosang < math.cos(math.radians(10)): keep.append(b)
    return np.array(keep)

cx, cy, off = [], [], []
seg = defaultdict(list)  # segmento (arredondado) -> células que o usam
for f in feats:
    anel = f['geometry']['coordinates'][0]
    k = cantos(anel)
    assert len(k) == 6, (f['properties']['cell_id'], len(k))
    c = k.mean(0)
    cx.append(round(c[0] * 1000)); cy.append(round(c[1] * 1000))
    off.extend(np.round((k - c) * 1000).astype(int).ravel().tolist())
    for i in range(len(anel) - 1):
        pass
assert max(map(abs, off)) < 127

# Divisa: para cada par de hexágonos vizinhos (centroides próximos) com bioma primário
# diferente, a aresta comum são os dois vértices de A mais próximos do centroide de B.
C = np.array([[x / 1000, y / 1000] for x, y in zip(cx, cy)])
K = np.array(off).reshape(-1, 6, 2) / 1000 + C[:, None, :]
bio = np.array([biomas[i] for i in ids])
esc = 0.5  # baldes de 0,5 grau
bal = defaultdict(list)
for i, (x, y) in enumerate(C): bal[(int(x // esc), int(y // esc))].append(i)
passo = np.median([np.linalg.norm(K[i, 0] - K[i, 3]) for i in range(0, len(C), 50)])  # diâmetro do hexágono
divisa, viz = [], 0
for i, (x, y) in enumerate(C):
    gx, gy = int(x // esc), int(y // esc)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for j in bal.get((gx + a, gy + b), []):
                if j <= i: continue
                if np.linalg.norm(C[i] - C[j]) > 1.05 * passo: continue
                viz += 1
                if bio[i] == bio[j]: continue
                dd = np.linalg.norm(K[i] - C[j], axis=1); v = np.argsort(dd)[:2]
                p, q = K[i, v[0]], K[i, v[1]]
                divisa.append([round(p[0], 3), round(p[1], 3), round(q[0], 3), round(q[1], 3)])
compart = viz
b64 = lambda arr: base64.b64encode(arr.tobytes()).decode()
geo = {'n': len(ids), 'cell_id': b64(np.array(ids, '<i4')), 'cx': b64(np.array(cx, '<i4')), 'cy': b64(np.array(cy, '<i4')),
       'off': b64(np.array(off, 'i1')), 'bioma': ''.join('A' if biomas[i] == 'Amazon' else 'C' for i in ids),
       'divisa': divisa, 'escala': 1000}
json.dump(geo, open(f'{out}/geo.json', 'w'), separators=(',', ':'))

# Valores: para cada intervalo, NAT→PAS e PAS→TMP em ha inteiros, na mesma ordem de células
ints = sorted(d.t0.unique())
val = {'intervalos': [[int(t), int(t) + 5, int(t == 2020)] for t in ints], 'r': [], 'c': []}
for t in ints:
    s = d[d.t0 == t].set_index('cell_id').loc[ids]
    val['r'].append(b64(np.clip(np.round(s.replenishment_ha.values), 0, 65535).astype('<u2')))
    val['c'].append(b64(np.clip(np.round(s.consolidation_ha.values), 0, 65535).astype('<u2')))
json.dump(val, open(f'{out}/valores.json', 'w'), separators=(',', ':'))

h = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
print('células', len(ids), '| pares de vizinhos', compart, '| arestas de divisa', len(divisa))
print('sha256 entrada grade', h(grade)); print('sha256 entrada tabela', h(tab))
