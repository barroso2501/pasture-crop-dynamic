"""Validate the versioned supplement, manuscript links and canonical preservation."""
from pathlib import Path
from decimal import Decimal as D
import argparse
import csv
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
CONFIG = 'config/victor_gap_sensitivity_v1'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rows(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def run(root):
    protected = json.loads((root / CONFIG / 'protected_baseline_sha256_v1.json').read_text())
    for name, digest in protected['sha256'].items():
        require(sha(root/name) == digest, 'Canonical/historical bytes changed: '+name)
    release = json.loads((root/CONFIG/'incorporation_sha256_v1.json').read_text())
    for name, digest in release['sha256'].items():
        require(sha(root/name) == digest, 'Incorporation file changed: '+name)
    manifest = json.loads((root/CONFIG/'source_manifest_v1.json').read_text())
    for item in manifest['upstream_files']:
        require(sha(root/item['local_path']) == item['sha256'], 'Contributor source changed')
        require((root/item['local_path']).stat().st_size == item['bytes'], 'Contributor byte size')
    numerical = json.loads((root/'outputs/validation/victor_gap_sensitivity_v1/numerical_review_v1.json').read_text())
    require(numerical['status']=='PASS_FOR_ATTRIBUTED_SUPPLEMENTARY_INCORPORATION', 'Missing numerical audit')
    require(numerical['raw_rows']==1081 and numerical['original_summaries_reproduced']==3, 'Audit population')
    require(not numerical['matrix_or_events_changed'] and not numerical['new_native_or_raster_run'], 'Scope promoted')
    for name, digest in numerical['summary_output_sha256'].items():
        require(sha(root/name)==digest, 'Audited output changed')
    synthetic=json.loads((root/'outputs/validation/victor_gap_sensitivity_v1/synthetic_review_v1.json').read_text())
    require(synthetic['status']=='PASS' and synthetic['supplied_cases']==13 and not synthetic['native_raster_execution'], 'Synthetic scope')
    figure=json.loads((root/'figures/victor_gap_sensitivity_v1/figure_manifest_v1.json').read_text())
    for key in ('source_sha256','output_sha256'):
        for name,digest in figure[key].items():
            require(sha(root/name)==digest, 'Figure source/output changed')
    summary=rows(root/'outputs/summary/victor_gap_sensitivity_v1/pooled_rules_v1.csv')
    require([x['rule'] for x in summary]==['r0','r1','r2'], 'Missing rule')
    require({x['total_original_pas_tmp_ha'] for x in summary}=={'13647624.566'}, 'Original denominator changed')
    for x in summary:
        require(abs(D(x['pct_original_pas_tmp'])-100*D(x['reentry_ha'])/D(x['total_original_pas_tmp_ha'])) < D('1e-23'), 'Pooled ratio mismatch')
        require(abs(D(x['pct_original_reentry_retained'])-100*D(x['reentry_ha'])/D(summary[0]['reentry_ha'])) < D('1e-23'), 'Retention ratio mismatch')
    claims=rows(root/CONFIG/'supplementary_claim_register_v1.csv')
    require([x['supplementary_claim_id'] for x in claims]==[f'VGS00{i}' for i in range(1,8)], 'Supplement claim IDs')
    for x in claims:
        require(x['canonical_matrix_member']=='False' and x['population']=='contributor_Cerrado_pixel_mask', 'Population promoted')
        require(sha(root/x['source_relative_path'])==x['source_sha256'], 'Claim derivative source mismatch')
    draft=root/'manuscript/integrated_v2/pasture_crop_dynamics_integrated_draft_v2.md'
    text=draft.read_text()
    old=(root/'manuscript/integrated_v1/pasture_crop_dynamics_integrated_draft_v1.md').read_text()
    require(set(re.findall(r'P9A\d{3}',text))==set(re.findall(r'P9A\d{3}',old)), 'Canonical finding IDs changed')
    for term in ('### 2.7 Supplementary Cerrado','### 3.8 Supplementary Cerrado','13.647625','8.195%','6.763%',
                 '82.5%','0.524 ha','1.645 ha','23.7%','85.9%','80.880%','classification confusion',
                 '18,426 ha','do not replace the canonical 8.184336%', manifest['upstream_commit']):
        require(term in text, 'Draft omits result or limit: '+term)
    for paragraph in old.split('\n\n'):
        # All canonical analytical paragraphs are retained verbatim; navigation
        # link paths, edition metadata and data-status additions are versioned.
        if paragraph.startswith(('**Integrated analytical','This is the first integrated')):
            continue
        expected=paragraph.replace('(table01_estimands_and_populations_v1.md)', '(../integrated_v1/table01_estimands_and_populations_v1.md)')
        expected=expected.replace('(table02_key_results_v1.md)', '(../integrated_v1/table02_key_results_v1.md)')
        require(expected in text, 'A canonical draft paragraph was changed or omitted')
    links=0
    for name in release['sha256']:
        if not name.endswith('.md') or '/upstream/' in name:
            continue
        path=root/name
        for target in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',path.read_text()):
            if target.startswith(('http:','https:','#','mailto:')):
                continue
            require((path.parent/target.split('#')[0]).exists(), 'Broken local link: '+name+' -> '+target)
            links+=1
    record=dict(status='PASS_FOR_VERSIONED_SUPPLEMENT_AND_DRAFT',date='2026-12-02',
                baseline_commit=protected['baseline_commit'],upstream_commit=manifest['upstream_commit'],
                protected_prior_files=len(protected['sha256']),incorporation_files_pinned=len(release['sha256']),
                original_source_files=len(manifest['upstream_files']),supplied_synthetic_cases=13,
                numerical_raw_rows=1081,derived_summary_tables=5,english_figure_formats=3,
                supplementary_claims=7,canonical_matrix_version='v4.4',canonical_events_version='v6',
                canonical_matrix_or_events_changed=False,canonical_draft_paragraphs_retained=True,
                local_links_checked=links,new_native_raster_run=False,public_release_or_doi_ready=False,
                scope='Attributed external Cerrado summary/logic verification and manuscript incorporation, not thematic accuracy or exhaustive alternation.')
    dest=root/'outputs/validation/victor_gap_sensitivity_v1/incorporation_validation_v1.json'
    dest.write_text(json.dumps(record,indent=2)+'\n')
    return record


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,default=ROOT)
    print(json.dumps(run(ap.parse_args().root),indent=2))
