#!/usr/bin/env python3
"""Which single column best separates confidence level 1 from level 2?
For every numeric column (and a few derived ones) print the rank-separation
statistic AUC = P(value in level 1 > value in level 2), ties counted half,
with the number of rows that have a value in each level.
AUC near 1 or 0 means the column alone nearly sorts the two levels.
Descriptive only: about 70 columns are tried on 55 rows.
Usage: python3 scripts/level_split.py data/bh_two_body_orbit.csv
"""
import csv, sys
rows = list(csv.DictReader(open(sys.argv[1])))
def num(v):
    try: return float(v)
    except Exception: return None
derived = {
 'parallax_over_error': lambda x: num(x['parallax']) / num(x['parallax_error']) if num(x['parallax_error']) else None,
 'a0_over_error': lambda x: num(x['semi_major_axis']) / num(x['semi_major_axis_error']) if num(x['semi_major_axis_error']) else None,
 'period_over_error': lambda x: num(x['period']) / num(x['period_error']) if num(x['period_error']) else None,
 'm2_lower_minus_3': lambda x: num(x['m2_lower']) - 3 if num(x['m2_lower']) is not None else None,
 'mf_lower': lambda x: num(x['mass_function_astro_lower']),
}
cols = [c for c in rows[0] if c not in ('confidence_level', 'source_id', 'bit_index')]
out = []
def auc(get):
    a = [get(x) for x in rows if x['confidence_level'] == '1']; a = [v for v in a if v is not None]
    b = [get(x) for x in rows if x['confidence_level'] == '2']; b = [v for v in b if v is not None]
    if len(a) < 10 or len(b) < 10: return None
    s = sum((u > v) + 0.5 * (u == v) for u in a for v in b) / (len(a) * len(b))
    return s, len(a), len(b)
for c in cols:
    r = auc(lambda x, c=c: num(x[c]))
    if r: out.append((abs(r[0] - 0.5), c, r))
for c, f in derived.items():
    r = auc(f)
    if r: out.append((abs(r[0] - 0.5), c, r))
print('column,auc_level1_over_level2,n_level1,n_level2')
for _, c, (s, na, nb) in sorted(out, reverse=True):
    print('%s,%.3f,%d,%d' % (c, s, na, nb))
