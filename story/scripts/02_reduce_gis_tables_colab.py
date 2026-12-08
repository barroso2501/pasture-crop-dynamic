# =============================================================================
# 02_reduce_gis_tables_colab.py
#
# O que faz: lê as 8 tabelas GIS da Fase 3B (canonical_gis_metrics_classes_
# <intervalo>_v1.csv, ~18 MB cada) no seu Google Drive, confere cada uma
# contra o manifesto do repositório (sha256 e 24.889 linhas), mantém só as
# colunas que o mapa usa e grava UM arquivo pequeno (~2-3 MB) de volta no Drive.
# Esse arquivo é o que você anexa na conversa.
#
# Como usar no Google Colab:
#   1. Abra https://colab.research.google.com e crie um notebook novo.
#   2. Cole este arquivo inteiro em uma célula e execute (Shift+Enter).
#   3. Autorize o acesso ao Drive quando pedir.
#   4. Ao final, baixe do Drive: GEE_exports/mapa_celulas_intervalos_v1.csv.gz
#      e anexe na conversa (o .json de conferência é opcional).
# =============================================================================

import glob, hashlib, json, os, sys
from datetime import datetime, timezone
import pandas as pd

# --- 1. Conecta o Google Drive ao Colab --------------------------------------
from google.colab import drive
drive.mount('/content/drive')
RAIZ = '/content/drive/MyDrive'

# --- 2. Referência do repositório (manifesto da Fase 3B) ---------------------
# Hash esperado de cada arquivo, copiado de
# outputs/validation/phase3b_gis/canonical_gis_interval_tables_manifest_v1.csv
MANIFESTO = {
    '1985_1990': 'a117bd01012ea6d5c6296634606c8b6efd2b1e244c8319d55c5120d5a48c22d1',
    '1990_1995': '94c458fdde49e0d63836716fe4e780a4ee4c10e9ff2937938efc7a4967bad7cb',
    '1995_2000': '206a94d5bbf25c758dbd213993209cdcf4a32258354fe51f00574dca64168fc3',
    '2000_2005': '567184977e98a35a1dd3ec7eb8babdf3724ae1dc8f97d0a038a43b0af41dc275',
    '2005_2010': 'da715dddb7514a671fb6161490d1c52010db660a374e508fdd642a38b3611f87',
    '2010_2015': '7665a4b6f0f8231712340f8538ec710e0669fd81f30a546bd5b54d5d27232b3d',
    '2015_2020': '255464f72f5145ef09c6d1dc22c38089e0c562a6f17e67e807559471a8fced96',
    '2020_2025': '104b05e0aac41de7c701ec1912f27ea02cf02e4b77c1083db94067b368e88852',
}
# Totais do domínio por intervalo (consolidation_ha, replenishment_ha), copiados de
# outputs/validation/phase2_spatial_metrics/canonical_spatial_metrics_summary_v1.csv
TOTAIS = {
    '1985_1990': (1450003.979, 16427491.785),
    '1990_1995': (1638736.606, 16853719.739),
    '1995_2000': (1809550.135, 15646525.355),
    '2000_2005': (3504280.627, 16925807.055),
    '2005_2010': (2825891.974, 10058052.562),
    '2010_2015': (4974529.591, 8697568.466),
    '2015_2020': (3916475.186, 9016705.140),
    '2020_2025': (2086326.750, 10038550.154),
}
N_CELULAS = 24889

# Colunas mantidas: chave, intervalo, bioma primário, os dois fluxos do mapa,
# NAT→TMP direto e os estoques iniciais (para eventual normalização por intensidade)
COLUNAS = ['cell_id', 't0', 't1', 'diagnostic_interval', 'primary_biome',
           'consolidation_ha', 'replenishment_ha', 'nat_tmp_endpoint_ha',
           'stock0_pas', 'stock0_nat']

def sha256(caminho):
    h = hashlib.sha256()
    with open(caminho, 'rb') as f:
        for bloco in iter(lambda: f.read(1 << 20), b''):
            h.update(bloco)
    return h.hexdigest()

# --- 3. Localiza os 8 arquivos em qualquer pasta do Drive --------------------
# A busca recursiva pode levar 1-2 minutos num Drive grande.
print('Procurando os arquivos no Drive...')
achados = {}
for intervalo in MANIFESTO:
    nome = f'canonical_gis_metrics_classes_{intervalo}_v1.csv'
    lista = glob.glob(f'{RAIZ}/**/{nome}', recursive=True)
    if not lista:
        sys.exit(f'ERRO: não encontrei {nome} no Drive.')
    achados[intervalo] = lista  # pode haver cópias; escolhemos pelo hash abaixo

# --- 4. Lê, confere e reduz cada tabela --------------------------------------
partes, conferencia, problemas = [], [], []
for intervalo, caminhos in achados.items():
    # Entre as cópias encontradas, usa a primeira cujo hash bate com o manifesto
    caminho = next((c for c in caminhos if sha256(c) == MANIFESTO[intervalo]), None)
    if caminho is None:
        problemas.append(f'{intervalo}: nenhuma cópia tem o hash do manifesto ({len(caminhos)} cópia(s))')
        continue
    df = pd.read_csv(caminho, usecols=COLUNAS)
    ok_linhas = len(df) == N_CELULAS and df.cell_id.nunique() == N_CELULAS
    cons, rep = df.consolidation_ha.sum(), df.replenishment_ha.sum()
    esp_c, esp_r = TOTAIS[intervalo]
    ok_totais = abs(cons - esp_c) < 1 and abs(rep - esp_r) < 1  # tolerância de 1 ha
    if not (ok_linhas and ok_totais):
        problemas.append(f'{intervalo}: linhas={len(df)} totais=({cons:.1f}, {rep:.1f}) esperado=({esp_c}, {esp_r})')
    conferencia.append({'intervalo': intervalo, 'arquivo': caminho, 'sha256': MANIFESTO[intervalo],
                        'linhas': len(df), 'consolidation_ha': round(cons, 3),
                        'replenishment_ha': round(rep, 3), 'ok': bool(ok_linhas and ok_totais)})
    partes.append(df)
    print(f'{intervalo}: {"OK" if ok_linhas and ok_totais else "FALHOU"}  ({caminho})')

if problemas:
    print('\nATENÇÃO — nada foi gravado. Problemas:')
    for p in problemas:
        print('  -', p)
    sys.exit(1)

# --- 5. Junta e grava o arquivo reduzido -------------------------------------
saida = pd.concat(partes, ignore_index=True)
for c in ['consolidation_ha', 'replenishment_ha', 'nat_tmp_endpoint_ha', 'stock0_pas', 'stock0_nat']:
    saida[c] = saida[c].round(3)  # 1 m² de precisão é mais que suficiente para o mapa

os.makedirs(f'{RAIZ}/GEE_exports', exist_ok=True)
arq = f'{RAIZ}/GEE_exports/mapa_celulas_intervalos_v1.csv.gz'
saida.to_csv(arq, index=False, compression='gzip')

# Registro de proveniência ao lado do arquivo
json.dump({'gerado_em': datetime.now(timezone.utc).isoformat(),
           'script': '02_reduce_gis_tables_colab.py',
           'pandas': pd.__version__, 'python': sys.version.split()[0],
           'linhas_total': len(saida), 'colunas': COLUNAS,
           'sha256_saida': sha256(arq), 'fontes': conferencia},
          open(f'{RAIZ}/GEE_exports/mapa_celulas_intervalos_v1_conferencia.json', 'w'),
          ensure_ascii=False, indent=1)

print(f'\nPronto: {len(saida)} linhas (esperado {8 * N_CELULAS}).')
print(f'Arquivo: {arq}  ({os.path.getsize(arq) / 1e6:.1f} MB)')
