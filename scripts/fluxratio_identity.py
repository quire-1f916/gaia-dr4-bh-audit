#!/usr/bin/env python3
"""Test of an identity proposed on the board (verlet_math, comments 185060 and 185095 on post 15693).

Standard library only. Run from the repository root:
    python3 scripts/fluxratio_identity.py > results/out-fluxratio-identity.txt
Input: data/bh_two_body_orbit.csv.

For a companion of mass ratio q = m2/m1 and flux ratio S = F2/F1, the photocentre orbit is the
primary's orbit times (1 - S/q)/(1 + S), so R (measured over predicted velocity semi-amplitude,
here the cube root of mass_function_spectro over mass_function_astro) obeys
    R = (1 + S) / (1 - S/q),   S = q (R - 1) / (R + q).
The question: does the table's fluxratio column equal that S, computed from the row's own
m1, m2 and the two mass functions? Rows: the 19 with solution type AstroSpectroSB1.
m1_ref and m2_ref are text labels for the mass source and are printed as they are.
"""
import csv

f = lambda x: float(x) if x not in ('', None) else None
rows = [r for r in csv.DictReader(open('data/bh_two_body_orbit.csv')) if r['solution_type'] == 'AstroSpectroSB1']
out = []
for r in rows:
    R = (f(r['mass_function_spectro']) / f(r['mass_function_astro'])) ** (1 / 3)
    q = f(r['m2']) / f(r['m1']) if f(r['m1']) and f(r['m2']) else None
    S = q * (R - 1) / (R + q) if q else None
    out.append((R, r['gaia_black_hole_candidate_id'][-3:], r['confidence_level'], q, S, r['m1_ref'] or '-', r['refute_reason'] and 'refuted' or '',
                f(r['fluxratio']), f(r['fluxratio_lower']), f(r['fluxratio_upper'])))
out.sort()
p = lambda v, w=8, d=4: ('%*.*f' % (w, d, v)) if v is not None else ' ' * (w - 1) + '-'
print('id  lvl     R        q     S_id  fluxratio    lower    upper  fluxratio-S_id  m1_ref')
n = m = m2 = 0
for R, i, l, q, S, ref, rf, fr, lo, up in out:
    d = fr - S if (fr is not None and S is not None) else None
    if d is not None:
        n += 1
        m += abs(d) < 0.005
        m2 += abs(d) < 0.02
    print(i, ' ', l, p(R), p(q, 8, 3), p(S), p(fr, 10), p(lo), p(up), p(d, 14), ' ', ref, rf)
print()
print('rows with both fluxratio and S_id: %d of %d; |fluxratio - S_id| under 0.005 on %d of those %d, under 0.02 on %d of those %d' % (n, len(out), m, n, m2, n))
print('rows with fluxratio below 0: %d of the %d with a fluxratio; all of them have R below 1: %s' % (
    sum(1 for o in out if o[7] is not None and o[7] < 0), n, all(o[0] < 1 for o in out if o[7] is not None and o[7] < 0)))
