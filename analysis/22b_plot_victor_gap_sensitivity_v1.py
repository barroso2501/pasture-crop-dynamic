"""Render an English supplementary display from the audited contributor summaries."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]


def render(root):
    data = root / 'outputs/summary/victor_gap_sensitivity_v1'
    def read(name):
        with (data / name).open(newline='') as f:
            return list(csv.DictReader(f))
    pooled, durations, periods = (read(n) for n in ('pooled_rules_v1.csv', 'original_duration_groups_v1.csv', 'interval_rules_v1.csv'))
    dest = root / 'figures/victor_gap_sensitivity_v1'
    dest.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans', 'font.size':10, 'svg.hashsalt':'victor-gaps-v1'})
    fig, (a, b) = plt.subplots(1, 2, figsize=(13.8, 5.6), gridspec_kw={'width_ratios':[1, 1.16]})
    fig.subplots_adjust(left=.065, right=.975, top=.82, bottom=.28, wspace=.25)
    colors = ['#9ecae1', '#6baed6', '#3182bd', '#08519c']
    names = ['1 year', '2 years', '3–4 years', '≥5 years']
    for ax in (a, b):
        ax.spines[['top', 'right']].set_visible(False)
        ax.grid(axis='y', color='#e5e5e5')
        ax.set_axisbelow(True)
    bottom = [0., 0., 0.]
    for fx, label, color in zip(('1ano', '2anos', '3-4anos', '5+anos'), names, colors):
        rs = [x for x in durations if x['original_duration'] == fx]
        values = [sum(float(x[r+'_pct_original_pas_tmp']) for x in rs) for r in ('r0','r1','r2')]
        a.bar(range(3), values, bottom=bottom, label=label, color=color, edgecolor='white', width=.58)
        bottom = [x+y for x,y in zip(bottom, values)]
    for i, x in enumerate(pooled):
        a.text(i, bottom[i]+.2, f"{float(x['pct_original_pas_tmp']):.2f}%", ha='center', weight='bold')
    a.set_xticks(range(3), ['Original', 'Fill 1-year\nbreaks', 'Fill ≤2-year\nbreaks'])
    a.set_ylim(0, 11.8)
    a.set_ylabel('Re-entry area / original PAS→TMP area (%)')
    a.set_title('a  Pooled sensitivity', loc='left', weight='bold')
    a.legend(title='Interruption length under the original rule', frameon=False, ncol=2,
             fontsize=9, title_fontsize=9, loc='upper center')
    for rule, label, color in zip(('r0','r1','r2'), ('Original','Fill 1-year breaks','Fill ≤2-year breaks'), ('#2166ac','#d6604d','#1b9e77')):
        values = [float(x[rule+'_pct_interval_pas_tmp']) for x in periods]
        b.plot(range(7), values, label=label, color=color, marker='o', markersize=5, linewidth=1.8)
    b.set_xticks(range(7), [x['interval'].replace('-', '–\n', 1) for x in periods], fontsize=9)
    b.set_ylim(0,16)
    b.set_ylabel('Re-entry area / interval PAS→TMP area (%)')
    b.set_title('b  Interval-specific sensitivity', loc='left', weight='bold')
    b.legend(frameon=False, loc='upper left', fontsize=9)
    fig.suptitle('Observed pasture re-entry: gap and short-interruption sensitivity', x=.065, y=.985,
                 ha='left', fontsize=14, weight='bold')
    fig.text(.065,.93,'Cerrado pixel mask • MapBiomas Collection 11 • seven intervals, 1985–2020', fontsize=11)
    fig.text(.065,.15,'Fixed pooled denominator: 13.648 million ha of original PAS→TMP interval conversions; not unique converted land.', fontsize=9)
    fig.text(.065,.105,'Colors in panel a retain the original interruption lengths. Longer interruptions are unchanged by design.', fontsize=9)
    fig.text(.065,.06,'Internal gaps: 0.524 ha summed across intervals. Early periods have shorter observation histories; zero in 1985–1990 is definitional.', fontsize=9)
    outputs = []
    for ext in ('png','svg','pdf'):
        p = dest / ('fig_s6_victor_gap_sensitivity_v1.'+ext)
        metadata = {'Date':None} if ext == 'svg' else {'CreationDate':None,'ModDate':None} if ext == 'pdf' else None
        fig.savefig(p, dpi=180, metadata=metadata)
        outputs.append(p)
    plt.close(fig)
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    record = {'new_analysis_or_fit':False, 'source_population':'Cerrado pixel mask, not canonical cells',
              'source_sha256':{(data/n).relative_to(root).as_posix():digest(data/n) for n in ('pooled_rules_v1.csv','original_duration_groups_v1.csv','interval_rules_v1.csv')},
              'output_sha256':{p.relative_to(root).as_posix():digest(p) for p in outputs}}
    (dest/'figure_manifest_v1.json').write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record,indent=2))


if __name__ == '__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,default=ROOT)
    render(ap.parse_args().root)
