"""Reproduce and audit the attributed Cerrado gap supplement (no raster execution).

Standard-library audit: python analysis/22a_review_victor_gap_sensitivity_v1.py
Add --synthetic for the contributor's 13 original cases (NumPy required).
Only files in outputs/summary/victor_gap_sensitivity_v1 and the new validation
directory are written. The canonical accounting and historical records are read-only.
"""
from pathlib import Path
from collections import defaultdict
from decimal import Decimal
import argparse
import ast
import contextlib
import csv
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import types

ROOT = Path(__file__).resolve().parents[1]
CONFIG = 'config/victor_gap_sensitivity_v1'
UPSTREAM = 'provenance/victor_gap_sensitivity_v1/upstream'
OUT = 'outputs/summary/victor_gap_sensitivity_v1'
VAL = 'outputs/validation/victor_gap_sensitivity_v1'
QS = tuple(f'{y}-{y+5}' for y in range(1985, 2020, 5))
GROUPS = ('observada', 'lacuna')
FX = ('1ano', '2anos', '3-4anos', '5+anos')
REG = ('r0', 'r1', 'r2')
STATES = ('reentrada', 'reentrada_anterior', 'primeira', 'incerto', 'inicial', 'nao_resolvido')
D = Decimal


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rows(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write_csv(path, records):
    records = list(records)
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, list(records[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(records)


def pct(n, denominator):
    return n * 100 / denominator if denominator else ''


def authenticate(root):
    manifest = json.loads((root / CONFIG / 'source_manifest_v1.json').read_text())
    for item in manifest['upstream_files']:
        path = root / item['local_path']
        require(path.stat().st_size == item['bytes'] and sha(path) == item['sha256'],
                'Contributor source changed: ' + item['local_path'])
    pins = json.loads((root / CONFIG / 'protected_baseline_sha256_v1.json').read_text())
    for name, digest in pins['sha256'].items():
        require(sha(root / name) == digest, 'Protected canonical/draft file changed: ' + name)
    require(manifest['upstream_commit'] == 'a296f696536cb14525262178a26ebc77f2be9fe3', 'Unexpected source edition')
    return manifest, pins


def derive(root):
    manifest, pins = authenticate(root)
    source = root / UPSTREAM / 'resultados'
    raw = rows(source / 'cerrado_lacunas.csv')
    data = {}
    for r in raw:
        key = tuple(r[k] for k in ('quinquenio', 'grupo', 'faixa', 'regra', 'estado_na_regra'))
        require(key not in data, 'Duplicate raw key')
        value = D(r['ha'])
        require(value.is_finite() and value >= 0, 'Invalid area')
        require(key[0] in QS, 'Unexpected interval')
        data[key] = value
    require(len(data) == 1081 and {k[0] for k in data} == set(QS), 'Incomplete raw table')

    def amount(qs=QS, groups=GROUPS, fx=FX, rules=REG, states=STATES):
        return sum((v for (q, g, f, r, e), v in data.items()
                    if q in qs and g in groups and f in fx and r in rules and e in states), D(0))

    old = defaultdict(Decimal)
    for r in rows(source / 'cerrado_acumulados.csv'):
        old[r['tabela'], r['chave'], r['item']] += D(r['ha'])
    max_closure = max_old = D(0)
    for q in QS:
        denominator = amount((q,), ('total_PAS_TMP',), ('',), ('',), ('',))
        composition = amount((q,), ('composicao_r0',), ('',), ('r0',))
        require(denominator > 0, 'Nonpositive denominator')
        max_closure = max(max_closure, abs(denominator - composition))
        nr = amount((q,), ('nao_resolvido_com_pasto_antes',), FX, ('r0',), ('so_lacuna', 'lacuna_e_classe_valida'))
        nr += amount((q,), ('nao_resolvido_sem_pasto_antes',), ('',), ('r0',), ('',))
        expected_nr = amount((q,), ('composicao_r0',), ('',), ('r0',), ('nao_resolvido',))
        max_closure = max(max_closure, abs(nr - expected_nr))
        for g in GROUPS:
            for fx in FX:
                totals = [amount((q,), (g,), (fx,), (r,)) for r in REG]
                max_closure = max(max_closure, max(totals) - min(totals))
        r0 = amount((q,), GROUPS, FX, ('r0',), ('reentrada',))
        expected_re = amount((q,), ('composicao_r0',), ('',), ('r0',), ('reentrada',))
        max_closure = max(max_closure, abs(r0 - expected_re))
        max_old = max(max_old, abs(denominator - old['PAS_TMP', q, 'total']))
        for r, tb in zip(REG, ('PAS_TMP_entrada', 'PAS_TMP_suav1', 'PAS_TMP_suav2')):
            retained = amount((q,), GROUPS, FX, (r,), ('reentrada', 'reentrada_anterior'))
            max_old = max(max_old, abs(retained - old[tb, q, 'reentrada']))
    require(max_closure <= D('.01') and max_old <= D('.01'), 'Closure/previous-result mismatch')

    denominator = amount(QS, ('total_PAS_TMP',), ('',), ('',), ('',))
    r0 = amount(QS, GROUPS, FX, ('r0',), ('reentrada',))
    summary = []
    for r in REG:
        retained = amount(QS, GROUPS, FX, (r,), ('reentrada', 'reentrada_anterior'))
        summary.append(dict(rule=r, total_original_pas_tmp_ha=denominator,
                            reentry_ha=retained, pct_original_pas_tmp=pct(retained, denominator),
                            pct_original_reentry_retained=pct(retained, r0)))
    durations = []
    for g, en in (('observada', 'valid_class_each_year'), ('lacuna', 'gap_within_interruption')):
        for fx in FX:
            record = dict(original_group=en, original_duration=fx)
            base = amount(QS, (g,), (fx,), ('r0',), ('reentrada',))
            for r in REG:
                n = amount(QS, (g,), (fx,), (r,), ('reentrada', 'reentrada_anterior'))
                record[r + '_reentry_ha'] = n
                record[r + '_pct_original_pas_tmp'] = pct(n, denominator)
                record[r + '_pct_original_row_retained'] = pct(n, base)
                record[r + '_earlier_reentry_ha'] = amount(QS, (g,), (fx,), (r,), ('reentrada_anterior',))
            durations.append(record)
    destinations = []
    for r in REG:
        for e in STATES:
            n = amount(QS, GROUPS, FX, (r,), (e,))
            destinations.append(dict(rule=r, destination=e, area_ha=n,
                                     pct_original_reentry=pct(n, r0)))
    periods = []
    for q in QS:
        den = amount((q,), ('total_PAS_TMP',), ('',), ('',), ('',))
        base = amount((q,), GROUPS, FX, ('r0',), ('reentrada',))
        record = dict(interval=q, total_original_pas_tmp_ha=den)
        for r in REG:
            n = amount((q,), GROUPS, FX, (r,), ('reentrada', 'reentrada_anterior'))
            record[r + '_reentry_ha'] = n
            record[r + '_pct_interval_pas_tmp'] = pct(n, den)
            record[r + '_pct_original_reentry_retained'] = pct(n, base)
        periods.append(record)
    middle = amount(QS, ('lacuna',), FX, ('r0',), ('reentrada',))
    edge = amount(QS, ('nao_resolvido_com_pasto_antes',), FX, ('r0',), ('so_lacuna', 'lacuna_e_classe_valida'))
    groups = [dict(group='valid_class_each_year', area_ha=r0-middle, counted_as_reentry='yes'),
              dict(group='gap_within_interruption', area_ha=middle, counted_as_reentry='yes'),
              dict(group='gap_immediately_before_return', area_ha=edge, counted_as_reentry='no_unresolved_current_spell')]
    output = root / OUT
    output.mkdir(parents=True, exist_ok=True)
    for name, records in [('pooled_rules_v1.csv', summary), ('original_duration_groups_v1.csv', durations),
                          ('original_reentry_destinations_v1.csv', destinations), ('interval_rules_v1.csv', periods),
                          ('gap_groups_v1.csv', groups)]:
        write_csv(output / name, records)

    # Run the contributor's summary producer unchanged on a temporary copy.
    with tempfile.TemporaryDirectory() as tmp:
        cp = Path(tmp) / 'cerrado_lacunas.csv'
        cp.write_bytes((source / cp.name).read_bytes())
        proc = subprocess.run([sys.executable, '-I', str(root / UPSTREAM / 'codigo/resumo_lacunas.py'), str(cp)],
                              capture_output=True, text=True, check=True)
        for name in ('resumo_lacunas.csv', 'resumo_lacunas_composicao.csv', 'resumo_lacunas_quinquenios.csv'):
            require(rows(Path(tmp) / name) == rows(source / name), 'Contributor summary differs: ' + name)
    validation = root / VAL
    validation.mkdir(parents=True, exist_ok=True)
    (validation / 'upstream_summary_stdout_v1.txt').write_text(proc.stdout)
    long_area = amount(QS, GROUPS, ('3-4anos', '5+anos'), ('r0',), ('reentrada',))
    claims = dict(total_original_pas_tmp_ha=str(denominator), original_reentry_ha=str(r0),
                  gap_within_interruption_ha=str(middle), gap_immediately_before_return_ha=str(edge),
                  pct_original_reentry_with_at_least_three_years=str(pct(long_area, r0)),
                  rules=[{k: str(v) for k, v in r.items()} for r in summary],
                  population='Cerrado pixel mask; summed original seven interval conversion areas',
                  unique_area=False, canonical_24889_cell_population=False,
                  physical_rotation_identified=False, thematic_accuracy_estimated=False,
                  unchanged_long_gaps_are_design_property=True, valid_labels_are_published_map_completeness=True)
    (output / 'claims_v1.json').write_text(json.dumps(claims, indent=2) + '\n')
    result = dict(status='PASS_FOR_ATTRIBUTED_SUPPLEMENTARY_INCORPORATION', date='2026-12-02',
                  upstream_commit=manifest['upstream_commit'], raw_rows=len(raw), intervals=len(QS),
                  source_files_authenticated=len(manifest['upstream_files']), prior_files_preserved=len(pins['sha256']),
                  matrix_version='v4.4', events_version='v6', matrix_or_events_changed=False,
                  original_summaries_reproduced=3, max_partition_residual_ha=str(max_closure),
                  max_previous_table_difference_ha=str(max_old), new_native_or_raster_run=False,
                  thematic_accuracy_validated=False, summary_output_sha256={p.relative_to(root).as_posix():sha(p) for p in sorted(output.glob('*'))},
                  limitation='The contributor supplied aggregate outputs and code; original tiles, raster completeness and native run logs were not independently authenticated.')
    (validation / 'numerical_review_v1.json').write_text(json.dumps(result, indent=2) + '\n')
    return result


def synthetic(root):
    """Execute exact selected source AST nodes; omit only raster I/O/imports.

    This is a local NumPy logic check, not execution of the native raster graph.
    Source files are authenticated before extracting these original functions.
    """
    import numpy as np
    authenticate(root)
    code = root / UPSTREAM / 'codigo'
    tree = ast.parse((code / 'testes_goias_c11.py').read_text())
    tree.body = [n for n in tree.body if isinstance(n, (ast.Assign, ast.For)) or
                 (isinstance(n, ast.FunctionDef) and n.name in ('motor', 'area_linhas'))]
    module = types.ModuleType('testes_goias_c11')
    module.np = np
    exec(compile(tree, 'testes_goias_c11.py', 'exec'), module.__dict__)
    tree = ast.parse((code / 'teste_lacunas.py').read_text())
    tree.body = [n for n in tree.body if isinstance(n, ast.Assign) or
                 (isinstance(n, ast.FunctionDef) and n.name in ('lacuna_na_entrada', 'estado', 'inicio', 'acumula', 'casos'))]
    namespace = {'np':np, 'T':module}
    exec(compile(tree, 'teste_lacunas.py', 'exec'), namespace)
    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        require(namespace['casos'](), 'Contributor synthetic cases failed')
    record = dict(status='PASS', date='2026-12-02', supplied_cases=13, numpy_version=np.__version__,
                  execution='Original source AST functions with geospatial imports and raster I/O omitted',
                  native_raster_execution=False, source_edited=False)
    dest = root / VAL
    dest.mkdir(parents=True, exist_ok=True)
    (dest / 'synthetic_stdout_v1.txt').write_text(log.getvalue())
    (dest / 'synthetic_review_v1.json').write_text(json.dumps(record, indent=2)+'\n')
    return record


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root', type=Path, default=ROOT)
    ap.add_argument('--synthetic', action='store_true')
    args = ap.parse_args()
    result = derive(args.root)
    if args.synthetic:
        result['synthetic_cases'] = synthetic(args.root)['supplied_cases']
    print(json.dumps(result, indent=2))
