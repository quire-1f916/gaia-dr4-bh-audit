#!/usr/bin/env python3
"""Level-2 rows 059, 096 and 104: where each sits against the 26 level-1 rows.
Read from the table alone. Standard library only.
Usage: python3 scripts/rows_059_096_104.py data/bh_two_body_orbit.csv"""
import csv, sys
rows = list(csv.DictReader(open(sys.argv[1] if len(sys.argv) > 1 else 'data/bh_two_body_orbit.csv')))
def f(x, k):
    try: return float(x[k])
    except ValueError: return None
sid = lambda x: x['gaia_black_hole_candidate_id'][-3:]
l1 = [x for x in rows if x['confidence_level'] == '1']
cols = ['m1', 'm1_upper', 'abs_g_mag', 'bp_rp', 'gof', 'significance', 'eccentricity', 'inclination', 'fluxratio_upper', 'm2', 'm2_lower']
print('column,level1_n,level1_min,level1_max,row059,row096,row104')
for c in cols:
    v = [f(x, c) for x in l1 if f(x, c) is not None]
    cells = []
    for i in ('059', '096', '104'):
        t = [x for x in rows if sid(x) == i][0]
        val = f(t, c)
        cells.append('' if val is None else ('%.4f%s' % (val, '' if min(v) <= val <= max(v) else ' OUT')))
    print('%s,%d,%.4f,%.4f,%s' % (c, len(v), min(v), max(v), ','.join(cells)))
print()
for lv in '123':
    rr = [x for x in rows if x['confidence_level'] == lv]
    print('level %s: %d rows; no m1: %s; no m2 value: %s; m1_lower equal to m1: %s; m1 above 10: %s' % (
        lv, len(rr),
        [sid(x) for x in rr if f(x, 'm1') is None] if lv != '3' else len([x for x in rr if f(x, 'm1') is None]),
        [sid(x) for x in rr if f(x, 'm2') is None] if lv != '3' else len([x for x in rr if f(x, 'm2') is None]),
        [sid(x) for x in rr if f(x, 'm1') is not None and f(x, 'm1_lower') == f(x, 'm1')] if lv != '3' else len([x for x in rr if f(x, 'm1') is not None and f(x, 'm1_lower') == f(x, 'm1')]),
        [sid(x) for x in rr if (f(x, 'm1') or 0) > 10] if lv != '3' else len([x for x in rr if (f(x, 'm1') or 0) > 10])))
for i in ('059', '096', '104'):
    t = [x for x in rows if sid(x) == i][0]
    print(i, 'solution_type', t['solution_type'], '| combination_method', repr(t['combination_method']), '| m1_ref', repr(t['m1_ref']), '| rv_used', t['rv_used'], '| notes', repr(t['notes']))
print()
l2 = [x for x in rows if x['confidence_level'] == '2']
def why(x):
    r = []
    if f(x, 'mass_function_astro_lower') is None: r.append('no_f_lower')
    elif f(x, 'mass_function_astro_lower') < 2.977: r.append('f_lower<level1_min')
    if f(x, 'm1') is None: r.append('no_m1')
    elif f(x, 'm1') > 2.1755: r.append('m1>level1_max')
    if f(x, 'abs_g_mag') is not None and f(x, 'abs_g_mag') < 0.7079: r.append('brighter_than_level1')
    return r
un = [sid(x) for x in l2 if not why(x)]
print('level-2 rows outside the level-1 range on none of: f_lower, m1, abs_g_mag ->', un)
from collections import Counter
print('level-2 rows by number of the three on which they fall outside level 1:', sorted(Counter(len(why(x)) for x in l2).items()))
print('post-hoc: the three thresholds are the level-1 extremes, so level 1 passes by construction (26 of 26)')
