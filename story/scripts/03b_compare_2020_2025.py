# =============================================================================
# 03b_compare_2020_2025.py — números da seção "2020–2025" da página
#
# O que faz: compara o intervalo diagnóstico 2020–2025 com 2015–2020 e grava
# story/data/diag_2020_2025.json, que 04_build_site.py injeta na página.
# Usa só dois arquivos já no pacote:
#   - story/data/story_data.json (saída de 01: fluxos, coorte, origem)
#   - story/data/mapa_celulas_intervalos_v1.csv.gz (saída de 02: valores por célula)
# Cálculos novos (não estão nas tabelas aceitas do repositório) — marcados "novo":
#   - nº de células com cada fluxo >= 100 ha (0,5% da célula);
#   - correlação de postos (Spearman) célula a célula entre 2015–20 e 2020–25.
#
# Uso (na raiz do repositório):
#   python3 -I story/scripts/03b_compare_2020_2025.py
# =============================================================================
import json, pathlib
import pandas as pd

STORY = pathlib.Path(__file__).resolve().parents[1]
d = json.loads((STORY / "data/story_data.json").read_text(encoding="utf-8"))
t = pd.read_csv(STORY / "data/mapa_celulas_intervalos_v1.csv.gz")
LIM = 100  # ha, mesmo limiar de "célula com fluxo" usado no mapa

def fl(grupo, t0):
    r = next(x for x in d["fluxos"][grupo] if x["t0"] == t0)
    return {"nat_pas": r["nat_pas"], "pas_tmp": r["pas_tmp"]}

def orig(t0):
    r = next(x for x in d["origem_pas_tmp"] if x["t0"] == t0)
    return {k: round(r[k] / r["total"] * 100, 1) for k in ("inicial", "primeira", "reentrada")}

def celulas(t0):
    x = t[t.t0 == t0]
    return {"nat_pas": int((x.replenishment_ha >= LIM).sum()), "pas_tmp": int((x.consolidation_ha >= LIM).sum())}

a = t[t.t0 == 2015].set_index("cell_id").sort_index()
b = t[t.t0 == 2020].set_index("cell_id").sort_index()
assert (a.index == b.index).all() and len(a) == 24889

coorte = {ano["ano"]: ano for ano in d["coorte"]["dominio"]["anos"]}
saida = {
    "fluxos": {g: {"a": fl(g, 2015), "b": fl(g, 2020)} for g in ("dominio", "amazonia", "cerrado")},
    "nat_pas_2005": fl("dominio", 2005)["nat_pas"],
    "origem": {"a": orig(2015), "b": orig(2020)},
    "celulas_novo": {"a": celulas(2015), "b": celulas(2020), "limiar_ha": LIM},
    "spearman_novo": {"nat_pas": round(a.replenishment_ha.corr(b.replenishment_ha, method="spearman"), 2),
                      "pas_tmp": round(a.consolidation_ha.corr(b.consolidation_ha, method="spearman"), 2)},
    "coorte": {k: {"a": coorte[2020][k], "b": coorte[2025][k]} for k in ("pas", "tmp", "oag")},
}
(STORY / "data/diag_2020_2025.json").write_text(json.dumps(saida, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(saida, ensure_ascii=False))
