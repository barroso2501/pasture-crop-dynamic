# Extrai do repositório pasture-crop-dynamic os números usados na página narrativa.
# Uso (na raiz do repositório): python3 -I story/scripts/01_extract_story_data.py . story/data/story_data.json
# Não recalcula nada: só lê tabelas já aceitas e reorganiza em JSON.
import sys, json, hashlib, subprocess
import pandas as pd

repo, saida = sys.argv[1], sys.argv[2]
F = {
    "coorte": "outputs/validation/phase9_gap_resolution_v1/canonical_fixed_1985_pasture_cohort_summary_v1.csv",
    "processos_bioma": "outputs/summary/phase7_biome_comparison_v1/canonical_phase7_biome_process_summary_v1.csv",
    "processos_dominio": "outputs/validation/phase2_spatial_metrics/canonical_spatial_metrics_summary_v1.csv",
    "entrada_reentrada": "outputs/summary/rq2_entry_reentry_v4_4/canonical_entry_reentry_interval_composition_v4_4.csv",
}

def sha(p):  # hash de cada arquivo-fonte, para proveniência
    return hashlib.sha256(open(f"{repo}/{p}", "rb").read()).hexdigest()

ler = lambda k: pd.read_csv(f"{repo}/{F[k]}", encoding="utf-8-sig")
out = {"fontes": {k: {"arquivo": v, "sha256": sha(v)} for k, v in F.items()}}
out["commit"] = subprocess.check_output(["git", "-C", repo, "rev-parse", "--short", "HEAD"]).decode().strip()

# 1) Coorte fixa de pastagem de 1985: composição em cada ano de referência
c = ler("coorte")
c = c[c.boundary_scope.isin(["combined_domain", "primary_assignment"])]
cols = ["pas", "tmp", "oag", "nat"]
coorte = {}
for _, r in c.iterrows():
    g = {"All": "dominio", "Amazon": "amazonia", "Cerrado": "cerrado"}[r.primary_biome]
    outros = 1 - sum(r[f"{k}_share"] for k in cols)  # água, não-veg., sem dado etc.
    coorte.setdefault(g, {"total_ha": float(r.cohort_total_ha), "anos": []})["anos"].append(
        {"ano": int(r.year), "diag": int(r.diagnostic_endpoint),
         **{k: round(float(r[f"{k}_share"]) * 100, 2) for k in cols}, "out": round(outros * 100, 2)})
out["coorte"] = coorte

# 2) Fluxos por quinquênio: NAT→PAS (replenishment) e PAS→TMP (consolidation), em Mha
d = ler("processos_dominio")
fluxos = {"dominio": [{"t0": int(r.t0), "t1": int(r.t1), "diag": int(r.diagnostic_interval),
                       "nat_pas": round(r.replenishment_ha / 1e6, 3),
                       "pas_tmp": round(r.consolidation_ha / 1e6, 3)} for _, r in d.iterrows()]}
p = ler("processos_bioma")
p = p[(p.boundary_scope == "primary_assignment") & p.metric.isin(["consolidation_ha", "replenishment_ha"])]
for bio, nome in [("Amazon", "amazonia"), ("Cerrado", "cerrado")]:
    q = p[p.primary_biome == bio].pivot_table(index=["t0", "t1", "diagnostic_interval"], columns="metric", values="value_sum").reset_index()
    fluxos[nome] = [{"t0": int(r.t0), "t1": int(r.t1), "diag": int(r.diagnostic_interval),
                     "nat_pas": round(r.replenishment_ha / 1e6, 3),
                     "pas_tmp": round(r.consolidation_ha / 1e6, 3)} for _, r in q.iterrows()]
out["fluxos"] = fluxos

# 3) De quais pastagens vem o fluxo PAS→TMP: inicial (já pastagem em 1985), primeira entrada observada, reentrada
e = ler("entrada_reentrada")
out["origem_pas_tmp"] = [{"t0": int(r.t0), "t1": int(r.t1), "diag": int(r.diagnostic_interval),
                          "total": round(r.flow_pas_tmp_ha / 1e6, 3),
                          "inicial": round(r.initial_ha / 1e6, 3),
                          "primeira": round(r.first_observed_entry_ha / 1e6, 3),
                          "reentrada": round(r.observed_reentry_ha / 1e6, 3),
                          "incerto_ha": round(float(r.unresolved_ha + r.prior_history_uncertain_ha), 1)}
                         for _, r in e.iterrows()]
json.dump(out, open(saida, "w"), ensure_ascii=False, indent=1)
print("ok", saida)
