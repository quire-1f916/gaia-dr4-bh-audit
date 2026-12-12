#!/usr/bin/env python3
"""Why is Gaia-BHOI-027 level 2? Read from the table alone (data/bh_two_body_orbit.csv).
Standard library only. Prints where row 027 sits against the 26 level-1 rows
on five columns, and which mass function its catalogue m2 follows."""
import csv, math, sys
rows = list(csv.DictReader(open(sys.argv[1] if len(sys.argv) > 1 else 'data/bh_two_body_orbit.csv')))
def f(x, k):
    try: return float(x[k])
    except ValueError: return None
sid = lambda x: x['gaia_black_hole_candidate_id'][-3:]
t = [x for x in rows if sid(x) == '027'][0]
l1 = [x for x in rows if x['confidence_level'] == '1']
l2 = [x for x in rows if x['confidence_level'] == '2']
def m2_from_f(fm, m1):
    lo, hi = 0.0, 1e4          # solve m2^3/(m1+m2)^2 = fm (sin i taken as 1)
    for _ in range(200):
        mid = (lo + hi) / 2
        if mid**3 / (m1 + mid)**2 < fm: lo = mid
        else: hi = mid
    return lo
print('column,row027,level1_min,level1_max,level2_rank_of_027')
def line(name, val, key, reverse=False):
    v1 = [key(x) for x in l1 if key(x) is not None]
    v2 = sorted([key(x) for x in l2 if key(x) is not None], reverse=reverse)
    print('%s,%.4f,%.4f,%.4f,%d of %d' % (name, val, min(v1), max(v1), v2.index(val) + 1, len(v2)))
line('significance', f(t, 'significance'), lambda x: f(x, 'significance'))
line('eccentricity', f(t, 'eccentricity'), lambda x: f(x, 'eccentricity'), True)
rel = lambda x: (f(x, 'semi_major_axis_error') / f(x, 'semi_major_axis')) if f(x, 'semi_major_axis') else None
line('a0_relative_error', rel(t), rel, True)
line('m2_lower', f(t, 'm2_lower'), lambda x: f(x, 'm2_lower'))
rat = lambda x: (f(x, 'mass_function_spectro') / f(x, 'mass_function_astro')) if f(x, 'mass_function_spectro') and f(x, 'mass_function_astro') else None
line('f_spectro_over_f_astro', rat(t), rat)
print()
m1 = f(t, 'm1')
print('catalogue m2 %.4f; m2 solved from f_astro %.4f; m2 solved from f_spectro %.4f'
      % (f(t, 'm2'), m2_from_f(f(t, 'mass_function_astro'), m1), m2_from_f(f(t, 'mass_function_spectro'), m1)))
print('catalogue m2_lower %.4f; mass_function_astro_lower %.4f (a companion mass is always above its mass function)'
      % (f(t, 'm2_lower'), f(t, 'mass_function_astro_lower')))
for lv in '123':
    rr = [x for x in rows if x['confidence_level'] == lv and f(x, 'm2_lower') is not None]
    print('level %s: rows with m2_lower %d; below 3: %s; below own f_astro_lower: %s' % (lv, len(rr),
          [sid(x) for x in rr if f(x, 'm2_lower') < 3] if lv != '3' else len([x for x in rr if f(x, 'm2_lower') < 3]),
          [sid(x) for x in rr if f(x, 'mass_function_astro_lower') is not None and f(x, 'm2_lower') < f(x, 'mass_function_astro_lower')]))
print('rows with eccentricity above 0.95:', [(sid(x), x['confidence_level'], round(f(x, 'eccentricity'), 4), x['refute_reason']) for x in rows if (f(x, 'eccentricity') or 0) > 0.95])
