#!/usr/bin/env python3
"""The LIA velocity amplitude against the amplitude a dark companion would give.

Standard library only. Run from the repository root:
    python3 scripts/lia_check.py > results/out-lia-check.txt
Inputs: data/bh_two_body_orbit.csv, data/rvs_two_body_orbit_rows.csv (query in QUERIES.md).

rvs_two_body_orbit holds, per the DR4 documentation (25.18.6), a fit of two numbers to the
spectra (systemic velocity and semi-amplitude K1) with period, periastron epoch, eccentricity,
inclination and argument of periastron FIXED to a preliminary astrometric orbit. So K1 there is
measured from the spectra; the period and shape are not a second measurement.

If the companion is dark, the photocentre orbit is the visible star's orbit and the table's
astrometric elements predict
    K_pred [km/s] = 2 pi 4.74047 (a0 / plx) sin(i) / (P_yr sqrt(1 - e^2)),  plx = parallax - tentative_parallax_bias
The error given for K_pred combines the table's errors on a0, parallax and inclination only
(first order, uncorrelated); period and eccentricity errors are left out.
"""
import csv
import math

bh = {r['gaia_black_hole_candidate_id']: r for r in csv.DictReader(open('data/bh_two_body_orbit.csv'))}
f = float
print('row lvl type             P_table  P_lia    e_table e_lia  K_pred  +-     K_lia  +-     K_lia/K_pred  diff/sigma  fluxratio  refute_reason')
for r in csv.DictReader(open('data/rvs_two_body_orbit_rows.csv')):
    k = r['gaia_black_hole_candidate_id']
    x = bh[k]
    a, ae = f(x['semi_major_axis']), f(x['semi_major_axis_error'])
    p, pe = f(x['parallax']) - f(x['tentative_parallax_bias'] or 0), f(x['parallax_error'])
    i, ie = math.radians(f(x['inclination'])), math.radians(f(x['inclination_error']))
    P, e = f(x['period']), f(x['eccentricity'])
    kp = 2 * math.pi * 4.74047 * (a / p) * abs(math.sin(i)) / ((P / 365.25) * math.sqrt(1 - e * e))
    rel = math.sqrt((ae / a) ** 2 + (pe / p) ** 2 + (ie / abs(math.tan(i))) ** 2)
    kpe = kp * rel
    kl, kle = f(r['semi_amplitude_primary']), f(r['semi_amplitude_primary_error'])
    print('%s %s   %-16s %7.1f  %7.1f  %.2f    %.2f   %5.1f  %4.1f   %5.1f  %4.1f   %.2f          %+5.1f       %-9s  %s' % (
        k[-3:], x['confidence_level'], x['solution_type'], P, f(r['period']), e, f(r['eccentricity']),
        kp, kpe, kl, kle, kl / kp, (kl - kp) / math.hypot(kpe, kle), (x['fluxratio'] or '-')[:7], x['refute_reason'] or '-'))
