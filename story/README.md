# Story page: pasture, crops and native vegetation (PT/EN)

A bilingual (Portuguese/English) narrative web page built **only from accepted outputs of this repository**. It tells the stock-and-flow results in five movements:

1. **The 1985 pasture cohort**: 100 hectares of 1985 pasture and their class in each reference year (1985–2025).
2. **Two simultaneous flows**: native → pasture vs pasture → temporary crops in every five-year interval.
3. **Which pastures crops take over**: pasture present in 1985, first observed entry and re-entry (matrix v4.4 decomposition), plus four example annual trajectories.
4. **Where**: a hexagon map of the 24,889 canonical cells, plus Amazon/Cerrado panels.
   - **2020–2025 section**: what holds, changes and grows in the diagnostic interval versus 2015–2020. Its cell counts (≥ 100 ha) and cell-level rank correlations are new calculations from the reduced table (03b), not accepted repository outputs.
5. **Back to the opening question**.

The page computes nothing new. All figures are read from accepted tables, and the page footer lists each source file and its SHA-256.

## Layout

```
story/
├── README.md                  this file
├── COMO_USAR_PT.md            step-by-step guide (Portuguese)
├── requirements.txt           pandas, numpy (pinned)
├── PACKAGE_SHA256.csv         hashes of every file in story/ (written by 04)
├── template/index.template.html   page source; data injected at __DATA__
├── scripts/
│   ├── 01_extract_story_data.py      repo outputs -> data/story_data.json
│   ├── 02_reduce_gis_tables_colab.py Colab: 8 Phase 3B GIS tables -> data/mapa_celulas_intervalos_v1.csv.gz
│   ├── 03_prepare_map_data.py        grid + reduced table -> site/geo.json, site/valores.json
│   ├── 03b_compare_2020_2025.py      2020–25 vs 2015–20 comparison -> data/diag_2020_2025.json
│   └── 04_build_site.py              template + data -> site/index.html (+ optional trajetorias.json)
├── gee/21a_sample_example_trajectories_v1.js   random example pixels per trajectory type
├── data/
│   ├── story_data.json                          output of 01
│   ├── diag_2020_2025.json                      output of 03b
│   ├── mapa_celulas_intervalos_v1.csv.gz        output of 02 (199,112 rows = 24,889 cells x 8 intervals)
│   └── mapa_celulas_intervalos_v1_conferencia.json   provenance record of 02
└── site/                     deployable static page (index.html, geo.json, valores.json)
```

## Sources (commit `97e2fbb`)

| Page element | Source |
|---|---|
| 1985 cohort | `outputs/validation/phase9_gap_resolution_v1/canonical_fixed_1985_pasture_cohort_summary_v1.csv` (RQ1 revalidation: zero difference) |
| Domain flows | `outputs/validation/phase2_spatial_metrics/canonical_spatial_metrics_summary_v1.csv` |
| Biome flows | `outputs/summary/phase7_biome_comparison_v1/canonical_phase7_biome_process_summary_v1.csv` (`primary_assignment`) |
| Origin of pasture → crops | `outputs/summary/rq2_entry_reentry_v4_4/canonical_entry_reentry_interval_composition_v4_4.csv` |
| Map values | Phase 3B `canonical-gis-interval-tables-v1` (not in repo; reduced by 02, each input checked against `outputs/validation/phase3b_gis/canonical_gis_interval_tables_manifest_v1.csv`) |
| Map geometry | Phase 1 `canonical_spatial_grid_input_v1.geojson` (not in repo, 21 MB; SHA-256 `c3ce310b…`, as in `outputs/validation/phase1_spatial_support/canonical_spatial_support_validation_v1.json`) |

## Rebuild

From the repository root:

```bash
pip install -r story/requirements.txt
python3 -I story/scripts/01_extract_story_data.py . story/data/story_data.json
python3 -I story/scripts/03_prepare_map_data.py <path>/canonical_spatial_grid_input_v1.geojson story/data/mapa_celulas_intervalos_v1.csv.gz story/site
python3 -I story/scripts/03b_compare_2020_2025.py
python3 -I story/scripts/04_build_site.py [--trajectories <trajetorias_exemplo_v1.csv>]
```

Step 02 only runs again if the Phase 3B GIS tables change (Colab, reads them from Google Drive).
Rebuilding from these inputs reproduces the published `site/` byte for byte. This was checked on 2026-12-08.

To preview locally: `cd story/site && python3 -m http.server`, then open http://localhost:8000. The page fetches `geo.json` and `valores.json`, so opening `index.html` directly from disk shows an empty map.

## Reading caveats (also stated on the page)

- Flows are **gross** endpoint transitions per five-year interval. They make no deduction for pasture returning to native vegetation. In the Cerrado, part of native → pasture may be savanna/pasture classification switching.
- Co-occurrence of the two flows is not evidence that one causes the other.
- "Amazon" and "Cerrado" refer to each cell's primary assignment.
- 2020–2025 is a diagnostic update. The main inference window is 1985–2020.
- The example trajectories use didactic rules (sequence 1985–2020, phases of ≥ 2 years). They are not the canonical episode algorithm. Until `site/trajetorias.json` exists, the page shows schematic trajectories and labels them as schematic.

## Reproducibility level

Inputs are hashed, the code is versioned, the pipeline can be re-run (01 → 04) and the environment is pinned. Two gaps remain. The two large inputs (the Phase 3B tables and the Phase 1 grid) live on Google Drive and are not in the repository. The Colab step (02) records its Python and pandas versions in its provenance JSON but has no pinned environment.
