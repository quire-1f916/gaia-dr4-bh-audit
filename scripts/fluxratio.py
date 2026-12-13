"""The table's own fluxratio column (secondary over primary, G band) on every row that has one.
Reads data/bh_two_body_orbit.csv (argv[1]). For rows that also carry both mass functions, tests the
photocentre relation  a0/a1 = 1 - [F/(1+F)] * (m1+m2)/m2  against  (f_astro/f_spectro)^(1/3)."""
import csv, sys
f = lambda r, k: float(r[k]) if r[k] else None
print('id level type refute  F [lower, upper]  lower>0?  (fa/fs)^(1/3)  predicted_from_F  ')
n = 0
for r in csv.DictReader(open(sys.argv[1])):
    F = f(r, 'fluxratio')
    if F is None: continue
    n += 1
    lo, up = f(r, 'fluxratio_lower'), f(r, 'fluxratio_upper')
    fs, fa, m1, m2 = (f(r, k) for k in ('mass_function_spectro', 'mass_function_astro', 'm1', 'm2'))
    obs = pred = ''
    if fs and fa and m1 and m2:
        obs = '%.4f' % (fa / fs) ** (1 / 3)
        pred = '%.4f' % (1 - F / (1 + F) * (m1 + m2) / m2)
    flag = 'ABOVE ZERO' if lo > 0 else ('BELOW ZERO' if up < 0 else 'includes zero')
    print(r['gaia_black_hole_candidate_id'][-3:], r['confidence_level'], r['solution_type'], (r['refute_reason'] or '-').replace(' ', '_'),
          '%.4f [%.4f, %.4f]' % (F, lo, up), flag, obs, pred)
print('rows with a fluxratio:', n)
