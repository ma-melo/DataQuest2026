"""Read the saved Vega-Lite records. No re-training or network access required."""
import json
from pathlib import Path
from statistics import mean, median
from functools import lru_cache

ROOT = Path(__file__).resolve().parents[1]
PROFILES = ['Low fertility', 'Advanced transition', 'Early transition', 'High fertility']
INDICATORS = ['TFR', 'LEx', 'IMR', 'MedianAgePop']
YEARS = [*range(1950, 2030, 10), 2023]


@lru_cache
def notebook(index):
    path = next((ROOT / 'notebooks').glob(f'{index:02d}_*.ipynb'))
    return json.loads(path.read_text(encoding='utf-8'))['cells']


def datasets(index, cell):
    for output in notebook(index)[cell]['outputs']:
        html = ''.join(output.get('data', {}).get('text/html', []))
        if '"datasets":' in html:
            records, _ = json.JSONDecoder().raw_decode(html.split('"datasets":', 1)[1].lstrip())
            return list(records.values())
    raise ValueError(f'Missing Vega-Lite output in notebook {index}, cell {cell}')


decades = datasets(1, 30)[0]
history = {y: {r['LocID']: r for r in decades if r['Time'] == y} for y in YEARS[:-1]}
history[2023] = {r['LocID']: r for r in datasets(6, 11)[0]}
first, last = history[1950], history[2023]
consensus = datasets(4, 21)[0]
profiles = [[r for r in consensus if r['nome'] == name] for name in PROFILES]
ids = {r['LocID'] for r in consensus}
assert len(ids) == 237 and all(set(d) == ids for d in history.values())
assert all(r['Time'] == 2023 for r in last.values())
assert all(first[r['LocID']][k] == r[k] for r in datasets(1, 41)[0] for k in INDICATORS[:2])
both = sum(last[i]['TFR'] < first[i]['TFR'] and last[i]['LEx'] > first[i]['LEx'] for i in ids)
assert both == 233 and all(last[i]['LEx'] > first[i]['LEx'] for i in ids)
medians = {k: [median(d[i][k] for i in ids) for d in (first, last)] for k in INDICATORS}
averages = {k: [[mean(history[y][r['LocID']][k] for r in group) for y in YEARS]
                 for group in profiles] for k in INDICATORS}
scores = [[r['confianca'] for r in group] for group in profiles]
bins = [[sum(lo <= x < hi for x in group) for lo, hi in [(0, .6), (.6, .9), (.9, 1.01)]]
        for group in scores]
totals = list(map(sum, zip(*bins)))
assert totals == [54, 94, 89] and [len(g) for g in profiles] == [57, 77, 52, 51]
assert [v[0] for v in bins] == [0, 49, 5, 0]
assert all(next(r for r in d if r['LocID'] == 76)['nome'] == name
           for d, name in zip(datasets(4, 24)[:2], ['High fertility', 'Advanced transition']))

# First crossing below 2.1 and peak. No censoring before the last year.
initial = datasets(4, 24)[0]
crossed = {r['LocID']: r['ano_reposicao'] for r in datasets(2, 18)[0]}
peaks = {r['LocID']: r['ano_pico'] for r in datasets(2, 20)[0]}
curves = []
years50 = []
sizes = []
for cell, events in [(6, crossed), (21, peaks)]:
    km = datasets(5, cell)[0]
    series, ns = [], []
    for name in PROFILES[1:]:
        dates = [events.get(r['LocID'], 2101) for r in initial if r['nome'] == name
                 and events.get(r['LocID']) != 1950]
        ns.append(len(dates))
        points = [(int(r['ano']), 100 * (1 - r['sobrevivencia'])) for r in km if r['grupo'] == name]
        for y, percent in points:
            expected = sum(d <= y and (cell == 6 or d < 2100) for d in dates) / len(dates)
            assert abs(expected * 100 - percent) < 1e-6
        series.append(points)
    sizes.append(ns)
    curves.append(series)
    years50.append([min(y for y, v in s if v >= 50 - 1e-8) for s in series])
assert years50 == [[1973, 1992, 2044], [2042, 2023, 2090]]
assert sizes == [[33, 62, 138], [37, 62, 137]]
assert sum(y == 2100 for y in peaks.values()) == 75 and 237 - len(crossed) == 13
