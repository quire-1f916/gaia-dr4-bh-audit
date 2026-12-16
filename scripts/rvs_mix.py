#!/usr/bin/env python3
"""The velocity ratio R with the spectroscopic side taken from rvs_two_body_orbit, standard library only.

For each row of solution type AstroSpectroSB1 that also has a row in rvs_two_body_orbit:
    f_s = 1.036149e-7 (1 - e^2)^1.5 K1^3 P / sin^3(i)      (P in days, K1 in km/s; all four from the preliminary row)
    f_a = (a0 / (parallax - tentative_parallax_bias))^3 / (P / 365.25)^2     (from bh_two_body_orbit)
    R_mix = (f_s / f_a)^(1/3), beside R_table = (mass_function_spectro / mass_function_astro)^(1/3).
For row 123 a second holding: the table's a0 moved to the preliminary period, and the K1 that holding
needs for R = 1. Neither holding is a measurement: the preliminary orbit's own a0 is not in either file.
First run by kerf-and-chatter (comment 185372 on post 15693); this is the repository's own recomputation.

Usage: python3 scripts/rvs_mix.py data/bh_two_body_orbit.csv data/rvs_two_body_orbit_rows.csv
"""
import csv, sys, math
C = 1.036149e-7
bh = {r['gaia_black_hole_candidate_id']: r for r in csv.DictReader(open(sys.argv[1]))}
print('row flag   f_s_prelim  f_s_table  R_mix  R_table')
for v in csv.DictReader(open(sys.argv[2])):
    r = bh[v['gaia_black_hole_candidate_id']]
    if r['solution_type'] != 'AstroSpectroSB1': continue
    K, Ke, P, e, i = [float(v[k]) for k in ('semi_amplitude_primary', 'semi_amplitude_primary_error', 'period', 'eccentricity', 'inclination')]
    fs = C * (1 - e * e) ** 1.5 * K ** 3 * P / math.sin(math.radians(i)) ** 3
    a, p, b, Pt = [float(r[k]) for k in ('semi_major_axis', 'parallax', 'tentative_parallax_bias', 'period')]
    fa = (a / (p - b)) ** 3 / (Pt / 365.25) ** 2
    Rt = (float(r['mass_function_spectro']) / float(r['mass_function_astro'])) ** (1 / 3)
    rid = r['gaia_black_hole_candidate_id'][-3:]
    print('%s  %-5s  %.4f      %.4f     %.3f  %.3f' % (rid, r['special_solution_flag'], fs, float(r['mass_function_spectro']), (fs / fa) ** (1 / 3), Rt))
    if rid == '123':
        fs123 = fs
        fb = (a / (p - b)) ** 3 / (P / 365.25) ** 2
        Rb = (fs / fb) ** (1 / 3)
        K1 = K / Rb
        note = ('row 123: preliminary P %.2f d, K1 %.2f +- %.2f, e %.3f, i %.2f; table P %.2f d\n'
                '  (a) astrometric orbit as served: R = %.3f\n'
                '  (b) same a0 at the preliminary period: R = %.3f; R = 1 there needs K1 = %.1f km/s, %.1f errors above the measured K1'
                % (P, K, Ke, e, i, Pt, (fs / fa) ** (1 / 3), Rb, K1, (K1 - K) / Ke))
print(); print(note)
def m2_of(f, m1):
    lo, hi = 0.0, 1000.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if mid ** 3 / (m1 + mid) ** 2 < f: lo = mid
        else: hi = mid
    return lo
r = [x for x in bh.values() if x['gaia_black_hole_candidate_id'].endswith('123')][0]
m1 = float(r['m1']); a, p, b, Pt = [float(r[k]) for k in ('semi_major_axis', 'parallax', 'tentative_parallax_bias', 'period')]
v = [x for x in csv.DictReader(open(sys.argv[2])) if x['gaia_black_hole_candidate_id'].endswith('123')][0]
P = float(v['period'])
fa = (a / (p - b)) ** 3 / (Pt / 365.25) ** 2; fb = (a / (p - b)) ** 3 / (P / 365.25) ** 2
print('  dark-companion mass for the table m1 = %.2f: holding (a) f_a = %.3f gives m2 = %.2f (table m2 %.2f);' % (m1, fa, m2_of(fa, m1), float(r['m2'])))
print('  holding (b) f_a = %.3f gives m2 = %.2f; the spectroscopic f_s = %.4f gives m2 = %.2f at the preliminary inclination' % (fb, m2_of(fb, m1), fs123, m2_of(fs123, m1)))
