"""Export descriptive figures and readable tables from the recalculated outputs."""
import csv
import json
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / 'results'


def read_csv(path):
    """Read UTF-8 CSV without changing original study descriptions."""
    with path.open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def markdown_table(headers, rows):
    """Format calculated values for viewing on GitHub."""
    def cell(value):
        return str(value).replace('|', r'\|').replace('\n', ' ')
    return '\n'.join([
        '| ' + ' | '.join(map(cell, headers)) + ' |',
        '| ' + ' | '.join('---' for _ in headers) + ' |',
        *['| ' + ' | '.join(map(cell, row)) + ' |' for row in rows],
    ])


def bar_chart(path, title, subtitle, pairs, maximum, suffix=''):
    """Create a standalone, accessible SVG with a common zero-based scale."""
    width, left, plot_width = 840, 275, 470
    height = 125 + 46 * len(pairs)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">',
           f'<title>{escape(title)}</title>',
           f'<desc>{escape(subtitle + "; " + "; ".join(f"{label}: {value}{suffix}" for label, value in pairs))}</desc>',
           '<rect width="100%" height="100%" fill="white"/>',
           f'<text x="25" y="32" font-family="sans-serif" font-size="23" font-weight="bold" fill="#172a45">{escape(title)}</text>',
           f'<text x="25" y="57" font-family="sans-serif" font-size="13" fill="#475569">{escape(subtitle)}</text>']
    for i, (label, value) in enumerate(pairs):
        y = 82 + 46*i
        svg.extend([f'<text x="25" y="{y+20}" font-family="sans-serif" font-size="14" fill="#172a45">{escape(label)}</text>',
                    f'<rect x="{left}" y="{y}" width="{plot_width}" height="28" fill="#e8edf2" rx="3"/>',
                    f'<rect x="{left}" y="{y}" width="{plot_width*value/maximum:.2f}" height="28" fill="#315a80" rx="3"/>',
                    f'<text x="{left+plot_width+10}" y="{y+20}" font-family="sans-serif" font-size="14" font-weight="bold" fill="#172a45">{value:g}{suffix}</text>'])
    svg.append('</svg>')
    path.write_text('\n'.join(svg)+'\n', encoding='utf-8')


def main():
    # All plotted quantities come from computed outputs, not reference values.
    summary = json.loads((RESULTS/'recomputed_summary.json').read_text())
    figures = RESULTS/'figures'
    figures.mkdir(exist_ok=True)
    years = sorted(summary['years_from_primary_bibliography'].items())
    scenarios = summary['dve_scenarios_percent']
    scenario_labels = {'primary':'As coded', 'omit_nr':'Omit not reported',
                       'impute_nr':'Impute not reported as met',
                       'impute_nr_partial':'Impute NR and partial as met'}
    scenario_rows = [(scenario_labels[k], scenarios[k]) for k in scenario_labels]
    ev_labels = {'met':'Met', 'partial':'Partial', 'not_reported':'Not reported',
                 'single':'Single setting', 'inadequate':'Inadequate'}
    ev_rows = [(ev_labels[k], summary['ev_totals'][k]) for k in ev_labels]
    bar_chart(figures/'publication_years.svg', 'Primary studies by publication year',
              'Annual totals; perturbation-space breakdown is not reconstructed.', years, max(v for _,v in years))
    bar_chart(figures/'dve_scenarios.svg', 'DVE sensitivity scenarios',
              'Unweighted mean of study-level scores; scenarios are not validity bounds.', scenario_rows, 100, '%')
    bar_chart(figures/'ev_status_distribution.svg', 'Documented validity evidence',
              'Applicable study–criterion pairs; not-applicable entries excluded.', ev_rows, sum(v for _,v in ev_rows))
    # Derive a compact primary-study catalog from the actual report-to-study mapping.
    primary = sorted((r for r in read_csv(ROOT/'data/reports.csv') if r['analysis_role']=='primary'),key=lambda r:int(r['study_id']))
    fields = ['study_id','bib_key','title_latex','authors_latex','year_bibliographic','doi','url']
    with (RESULTS/'primary_studies.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields,extrasaction='ignore')
        writer.writeheader()
        writer.writerows(primary)
    sections = ['# Recomputed tables', 'These tables are generated from the available study-level data or explicitly reported aggregate inputs. They do not reproduce the complete set of manuscript tables.']
    for title, data in [('Encryption evidence',summary['corpus']['encryption']),('Task',summary['corpus']['task']),('IC3 evidence',summary['corpus']['ic3']),('Publication year',dict(years)),('DVE scenarios (%)',dict(scenario_rows)),('EV status counts',dict(ev_rows)),('PRISMA arithmetic from reported inputs',summary['prisma_from_reported_counts'])]:
        sections += [f'## {title}', markdown_table(['Category','Value'],data.items())]
    for title, file in [('EV criterion counts','ev_status_counts.csv'),('Recoverable sensitivity columns','sensitivity_recomputed_columns.csv'),('Recoverable stratification columns','strata_recomputed_columns.csv')]:
        records=read_csv(RESULTS/file)
        sections += [f'## {title}',markdown_table(list(records[0]),[r.values() for r in records])]
    (RESULTS/'tables.md').write_text('\n\n'.join(sections)+'\n',encoding='utf-8')
    print('Exported 3 descriptive SVG figures, computed tables and primary-study catalog.')


if __name__ == '__main__':
    main()
