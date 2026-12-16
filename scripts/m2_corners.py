#!/usr/bin/env python3
"""Companion mass of row 123 at the corners of the served errors, standard library only.

m2 is solved from f = m2^3 / (m1 + m2)^2 by bisection, for each mass function the two files give
(astrometric as served, with its lower and upper bounds; the same a0 at the preliminary period;
spectroscopic from the preliminary row with K1 one error down and up; spectroscopic as served
with its bounds), at m1 and at m1_upper. Then two checks over the whole table: the rows where m1
equals m1_lower, and the ratio of the served m2 to the m2 that the served median f gives at the
served m1.
First run by kerf-and-chatter (comment 185519 on post 15693); this is the repository's own recomputation.

Usage: python3 scripts/m2_corners.py data/bh_two_body_orbit.csv data/rvs_two_body_orbit_rows.csv
"""
import csv, sys, math
C = 1.036149e-7
def m2_of(f, m1):
    lo, hi = 0.0, 1000.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if mid ** 3 / (m1 + mid) ** 2 < f: lo = mid
        else: hi = mid
    return lo
rows = list(csv.DictReader(open(sys.argv[1])))
r = [x for x in rows if x['gaia_black_hole_candidate_id'].endswith('123')][0]
v = [x for x in csv.DictReader(open(sys.argv[2])) if x['gaia_black_hole_candidate_id'].endswith('123')][0]
F = lambda k: float(r[k])
m1, m1u = F('m1'), F('m1_upper')
print('row 123: m1 %.7f  m1_lower %.7f  m1_upper %.7f  m1_ref %s' % (m1, F('m1_lower'), m1u, r['m1_ref']))
print('         served m2 %.3f (%.3f to %.3f)' % (F('m2'), F('m2_lower'), F('m2_upper')))
K, Ke, P, e, i = [float(v[k]) for k in ('semi_amplitude_primary', 'semi_amplitude_primary_error', 'period', 'eccentricity', 'inclination')]
fs = lambda k: C * (1 - e * e) ** 1.5 * k ** 3 * P / math.sin(math.radians(i)) ** 3
fa_point = (F('semi_major_axis') / (F('parallax') - F('tentative_parallax_bias'))) ** 3 / (F('period') / 365.25) ** 2
fb = fa_point * (F('period') / P) ** 2
table = [
 ('astrometric, served mass_function_astro', F('mass_function_astro')),
 ('astrometric, served lower', F('mass_function_astro_lower')),
 ('astrometric, served upper', F('mass_function_astro_upper')),
 ('astrometric, point formula at %.1f d' % F('period'), fa_point),
 ('astrometric, same a0 at %.1f d' % P, fb),
 ('spectroscopic, preliminary row, K1 %.2f' % K, fs(K)),
 ('spectroscopic, preliminary row, K1 - 1 error', fs(K - Ke)),
 ('spectroscopic, preliminary row, K1 + 1 error', fs(K + Ke)),
 ('spectroscopic, served mass_function_spectro', F('mass_function_spectro')),
 ('spectroscopic, served lower', F('mass_function_spectro_lower')),
 ('spectroscopic, served upper', F('mass_function_spectro_upper')),
]
print('%-48s %8s  %s  %s' % ('holding', 'f', 'm2 at m1', 'm2 at m1_upper'))
for name, f in table:
    print('%-48s %8.4f  %8.3f  %8.3f' % (name, f, m2_of(f, m1), m2_of(f, m1u)))
have = [x for x in rows if x['m1'] not in ('', 'null')]
same = [x for x in have if x['m1'] == x['m1_lower']]
print()
print('rows with an m1: %d; rows where m1 equals m1_lower as text: %d' % (len(have), len(same)))
for x in same:
    print('  row %s  m1 %s  m1_upper %s  m1_ref %s  level %s' % (x['gaia_black_hole_candidate_id'][-3:], x['m1'], x['m1_upper'], x['m1_ref'], x.get('confidence_level', x.get('tier', '?'))))
print('rows where m1 equals m1_upper as text: %d' % len([x for x in have if x['m1'] == x['m1_upper']]))
refs = {}
for x in have: refs[x['m1_ref']] = refs.get(x['m1_ref'], 0) + 1
print('m1_ref counts over rows with an m1: %s' % sorted(refs.items()))
rat = []
for x in have:
    if x['m2'] in ('', 'null') or x['mass_function_astro'] in ('', 'null'): continue
    rat.append((float(x['m2']) / m2_of(float(x['mass_function_astro']), float(x['m1'])), x['gaia_black_hole_candidate_id'][-3:]))
rat.sort()
n = len(rat)
print('served m2 over m2(served median mass_function_astro, served m1): %d rows; lowest %.4f (row %s), median %.4f, highest %.4f (row %s); below 1 in %d'
      % (n, rat[0][0], rat[0][1], rat[n // 2][0], rat[-1][0], rat[-1][1], sum(1 for q, _ in rat if q < 1)))
print('row 123 in that list: %.4f' % [q for q, k in rat if k == '123'][0])
