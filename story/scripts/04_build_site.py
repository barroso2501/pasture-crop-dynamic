# =============================================================================
# 04_build_site.py — monta a página narrativa em story/site/
#
# O que faz:
#   1. injeta story/data/story_data.json (e diag_2020_2025.json, de 03b) no modelo story/template/index.template.html
#      e grava story/site/index.html;
#   2. (opcional) lê o CSV do GEE com trajetórias candidatas
#      (gee/21a_sample_example_trajectories_v1.js), confere cada sequência contra
#      as regras do sorteio, escolhe por tipo o candidato com menor "sorteio"
#      e grava story/site/trajetorias.json. Sem esse arquivo a página mostra
#      trajetórias esquemáticas, marcadas como tal;
#   3. atualiza story/PACKAGE_SHA256.csv com o hash de todos os arquivos do pacote.
#
# Uso (na raiz do repositório):
#   python3 -I story/scripts/04_build_site.py
#   python3 -I story/scripts/04_build_site.py --trajectories story/data/trajetorias_exemplo_v1.csv
#
# geo.json e valores.json vêm de 03_prepare_map_data.py e não são tocados aqui.
# =============================================================================
import argparse, csv, hashlib, json, pathlib, sys

STORY = pathlib.Path(__file__).resolve().parents[1]
FIRST, MAIN_LAST, LAST = 1985, 2020, 2025
NAT, PAS, TMP = 1, 2, 3  # grupos internos de config/constants.js


def regra_tipo(serie):
    """Recalcula o tipo de trajetória (1–4) a partir da série 1985–2025 de grupos.
    Devolve None se a série não cumpre as regras do script do GEE."""
    if len(serie) != LAST - FIRST + 1 or 0 in serie:
        return None  # 41 anos, todos com classe válida
    m = serie[: MAIN_LAST - FIRST + 1]  # 1985–2020 define o tipo
    chg = [m[i] != m[i - 1] for i in range(1, len(m))]
    # fases de pelo menos 2 anos: nenhuma mudança na 1ª/última posição nem duas seguidas
    if chg[0] or chg[-1] or any(a and b for a, b in zip(chg, chg[1:])):
        return None
    n = sum(chg)
    so_pt = all(g in (PAS, TMP) for g in m)
    if m[0] == PAS and m[-1] == TMP and n == 1:
        return 1
    if m[0] == NAT and m[-1] == TMP and n == 2 and PAS in m:
        return 2
    if m[0] == PAS and m[-1] == TMP and n == 3 and so_pt:
        return 3
    if m[0] == PAS and m[-1] == PAS and n == 2 and so_pt:
        return 4
    return None


def trajetorias(csv_path):
    linhas = list(csv.DictReader(open(csv_path, encoding="utf-8-sig")))
    if not linhas:
        sys.exit("ERRO: CSV de trajetórias vazio.")
    escolhidas, relatorio = {}, []
    for r in linhas:
        serie = [int(float(r[f"g{y}"])) for y in range(FIRST, LAST + 1)]
        tipo_gee, tipo_py = int(float(r["tipo"])), regra_tipo(serie)
        ok = tipo_gee == tipo_py
        relatorio.append((tipo_gee, ok))
        if not ok:
            print(f"  aviso: candidato descartado (GEE={tipo_gee}, recálculo={tipo_py}) célula {r['cell_id']}")
            continue
        cand = {"tipo": tipo_gee, "cell_id": int(float(r["cell_id"])), "lon": round(float(r["lon"]), 5),
                "lat": round(float(r["lat"]), 5), "sorteio": float(r["sorteio"]), "serie": serie,
                "codigos_mapbiomas": [int(float(r[f"c{y}"])) for y in range(FIRST, LAST + 1)]}
        if tipo_gee not in escolhidas or cand["sorteio"] < escolhidas[tipo_gee]["sorteio"]:
            escolhidas[tipo_gee] = cand
    for t in (1, 2, 3, 4):
        n = sum(1 for tg, ok in relatorio if tg == t and ok)
        print(f"  tipo {t}: {n} candidatos válidos" + ("" if t in escolhidas else "  <-- NENHUM"))
    if len(escolhidas) < 4:
        sys.exit("ERRO: falta pelo menos um tipo; aumente N_CELLS no script do GEE e rode de novo.")
    return [escolhidas[t] for t in (1, 2, 3, 4)]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trajectories", help="CSV exportado pelo script 21a do GEE")
    a = ap.parse_args()

    dados = json.loads((STORY / "data/story_data.json").read_text(encoding="utf-8"))
    diag = STORY / "data/diag_2020_2025.json"  # saída de 03b; sem ele a seção 2020–2025 fica vazia
    if diag.exists():
        dados["diag"] = json.loads(diag.read_text(encoding="utf-8"))
    else:
        print("  aviso: data/diag_2020_2025.json não existe; rode 03b_compare_2020_2025.py")
    modelo = (STORY / "template/index.template.html").read_text(encoding="utf-8")
    if "__DATA__" not in modelo:
        sys.exit("ERRO: o modelo não tem o marcador __DATA__.")
    site = STORY / "site"
    site.mkdir(exist_ok=True)
    (site / "index.html").write_text(modelo.replace("__DATA__", json.dumps(dados, ensure_ascii=False, separators=(",", ":"))), encoding="utf-8")
    print("index.html gravado")

    for f in ("geo.json", "valores.json"):
        if not (site / f).exists():
            print(f"  aviso: site/{f} não existe; rode 03_prepare_map_data.py (o mapa ficará vazio)")

    if a.trajectories:
        print("Conferindo trajetórias:")
        (site / "trajetorias.json").write_text(json.dumps(trajetorias(a.trajectories), ensure_ascii=False), encoding="utf-8")
        print("trajetorias.json gravado")

    # manifesto de hashes de todo o pacote story/ (exceto o próprio manifesto)
    linhas = [(str(p.relative_to(STORY.parent)), sha(p)) for p in sorted(STORY.rglob("*"))
              if p.is_file() and p.name != "PACKAGE_SHA256.csv" and "__pycache__" not in p.parts]
    with open(STORY / "PACKAGE_SHA256.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["path", "sha256"]); w.writerows(linhas)
    print(f"PACKAGE_SHA256.csv atualizado ({len(linhas)} arquivos)")


if __name__ == "__main__":
    main()
