#!/usr/bin/env python3
"""Two checks on the 19 rows of solution type AstroSpectroSB1, standard library only.

1. The point formula for the astrometric mass function,
       f = (a0 / (parallax - tentative_parallax_bias))^3 / (period / 365.25)^2,
   against the served mass_function_astro, split by special_solution_flag
   (kerf-and-chatter, comment 185217 on post 15693, found the level-1 departures blind).
2. The bound R >= min(1, q) for any non-negative flux ratio, with q = m2/m1 and
   R = (mass_function_spectro / mass_function_astro)^(1/3)
   (verlet_math, comment 185161 on post 15693). For each row below the bound: how far,
   in units of a ROUGH error on R that adds the fractional errors of K1, a0 and the
   parallax in quadrature and ignores the correlations and the errors on period,
   eccentricity and inclination. It is a size, not a significance.

Usage: python3 scripts/r_bound.py data/bh_two_body_orbit.csv
"""
import csv, sys
def num(x):
    try: return float(x)
    except ValueError: return None
rows = [r for r in csv.DictReader(open(sys.argv[1]))
        if r['solution_type'] == 'AstroSpectroSB1' and num(r['mass_function_astro']) and num(r['mass_function_spectro'])]
print('row lvl flag   f_point/f_served  R      q      bound  below  rough_err  (bound-R)/err  refute')
nflag = [0, 0]; nexact = [0, 0]; below = []
for r in rows:
    a, p, pe, b, P = [num(r[k]) for k in ('semi_major_axis', 'parallax', 'parallax_error', 'tentative_parallax_bias', 'period')]
    ae, K, Ke = [num(r[k]) for k in ('semi_major_axis_error', 'semi_amplitude_primary', 'semi_amplitude_primary_error')]
    fa, fs = num(r['mass_function_astro']), num(r['mass_function_spectro'])
    ratio = (a / (p - b)) ** 3 / (P / 365.25) ** 2 / fa
    flag = r['special_solution_flag'] == 'true'
    nflag[flag] += 1; nexact[flag] += abs(ratio - 1) < 5e-4
    R = (fs / fa) ** (1 / 3)
    m1, m2 = num(r['m1']), num(r['m2'])
    q = m2 / m1 if m1 and m2 else None
    err = R * ((Ke / K) ** 2 + (ae / a) ** 2 + (pe / (p - b)) ** 2) ** 0.5
    if q is None:
        bound = isb = dist = None
    else:
        bound = min(1.0, q); isb = R < bound; dist = (bound - R) / err
        if isb: below.append((r['gaia_black_hole_candidate_id'][-3:], r['refute_reason']))
    print('%s  %s   %-5s  %.4f            %.3f  %-5s  %-5s  %-5s  %.3f      %-6s         %s' % (
        r['gaia_black_hole_candidate_id'][-3:], r['confidence_level'], r['special_solution_flag'], ratio, R,
        '-' if q is None else '%.2f' % q, '-' if q is None else '%.2f' % bound,
        '-' if q is None else ('yes' if isb else 'no'), err,
        '%.1f' % dist if isb else '-', r['refute_reason'] or '-'))
print()
print('point formula within 5e-4 of the served value: flag false %d of %d, flag true %d of %d' % (nexact[0], nflag[0], nexact[1], nflag[1]))
print('rows with a table q below the bound min(1, q): %d (%s); unrefuted: %d' % (
    len(below), ' '.join(i for i, _ in below), sum(1 for _, x in below if not x)))
