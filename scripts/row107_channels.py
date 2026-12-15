#!/usr/bin/env python3
"""Row 107: what the candidate table's own columns allow for the two explanations raised on
the board (comments 183872, 183887, 183909 on post 15592) for K1 measured above K1 predicted.

Standard library only. Run from the repository root:
    python3 scripts/row107_channels.py > results/out-row107-channels.txt
Inputs: data/bh_two_body_orbit.csv, data/nss_two_body_orbit_two_row_sources.csv.

Channel 1, inclination. K_pred goes as sin(i). The largest it can be is at sin(i) = 1.
Channel 2, light from the companion. For masses m1, m2 and a flux ratio l = F2/F1 the
photocentre semi-major axis is a (m2/(m1+m2) - l/(1+l)), a the relative orbit, while the
star's own orbit, which the velocities see, is a m2/(m1+m2). Given m1 (the table's value),
the SB1 row's mass function f = m2^3 sin^3(i) / (m1+m2)^2 fixes m2 for a given inclination,
Kepler's third law fixes a, and the table's a0 / parallax then fixes l.
The inclination is the astrometric fit's and m1 is the table's isochrone estimate; both are
inputs here, not checked. Nothing below says what the companion is.
Last part: on the 19 combined rows, the cube root of mass_function_spectro over
mass_function_astro is the same measured-over-predicted K ratio, from a combined fit (not two
independent fits).
"""
import csv
import math

f = float
rows = list(csv.DictReader(open('data/bh_two_body_orbit.csv')))
x = [r for r in rows if r['gaia_black_hole_candidate_id'].endswith('107')][0]
spe = [r for r in csv.DictReader(open('data/nss_two_body_orbit_two_row_sources.csv'))
       if r['source_id'] == x['source_id'] and r['solution_type'] == 'SB1'][0]

a0, plx_raw, bias = f(x['semi_major_axis']), f(x['parallax']), f(x['tentative_parallax_bias'])
P, e, inc, ince = f(x['period']), f(x['eccentricity']), f(x['inclination']), f(x['inclination_error'])
K, Ke = f(spe['semi_amplitude_primary']), f(spe['semi_amplitude_primary_error'])
Ps, es = f(spe['period']), f(spe['eccentricity'])
fspec = 1.0361e-7 * K ** 3 * Ps * (1 - es * es) ** 1.5
C = 2 * math.pi * 4.74047


def kpred(plx, sini):
    return C * (a0 / plx) * sini / ((P / 365.25) * math.sqrt(1 - e * e))


print('Row 107, source_id %s' % x['source_id'])
print('measured K1 (SB1 row) %.2f +- %.2f km/s; SB1 mass function %.2f Msun' % (K, Ke, fspec))
print()
print('CHANNEL 1: inclination %.1f +- %.1f deg, sin(i) = %.4f' % (inc, ince, math.sin(math.radians(inc))))
for label, plx in (('parallax - bias', plx_raw - bias), ('raw parallax   ', plx_raw)):
    k0 = kpred(plx, math.sin(math.radians(inc)))
    k1 = kpred(plx, 1.0)
    print('  %s: K_pred %.1f at the fitted inclination, %.1f at sin(i) = 1; sin(i) needed for %.1f: %.3f'
          % (label, k0, k1, K, K / k1))
print()
print('CHANNEL 2: light from the companion. Table columns: m1 %s [%s, %s], m2 limits [%s, %s], fluxratio limits [%s, %s]'
      % (x['m1'], x['m1_lower'], x['m1_upper'], x['m2_lower'], x['m2_upper'], x['fluxratio_lower'], x['fluxratio_upper']))


def solve(m1, inc_deg, plx):
    s3 = math.sin(math.radians(inc_deg)) ** 3
    lo, hi = 0.01, 1000.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if mid ** 3 * s3 / (m1 + mid) ** 2 < fspec:
            lo = mid
        else:
            hi = mid
    m2 = (lo + hi) / 2
    a = ((m1 + m2) * (Ps / 365.25) ** 2) ** (1 / 3)
    beta = m2 / (m1 + m2) - (a0 / plx) / a
    return m2, a, beta / (1 - beta)


print('  m1     incl   parallax used     m2 needed   relative orbit AU   flux ratio needed')
for m1 in (f(x['m1_lower']), f(x['m1']), f(x['m1_upper'])):
    for i_ in (inc - ince, inc, inc + ince):
        for label, plx in (('with bias', plx_raw - bias), ('raw      ', plx_raw)):
            m2, a, l = solve(m1, i_, plx)
            print('  %5.2f  %5.1f  %s       %6.2f      %6.3f              %6.3f' % (m1, i_, label, m2, a, l))
print()
print('COMBINED ROWS: cube root of mass_function_spectro / mass_function_astro (measured over predicted K, one combined fit)')
v = []
for r in rows:
    if r['solution_type'] == 'AstroSpectroSB1' and r['mass_function_spectro'] and r['mass_function_astro']:
        q = (f(r['mass_function_spectro']) / f(r['mass_function_astro'])) ** (1 / 3)
        v.append((q, r['gaia_black_hole_candidate_id'][-3:], r['confidence_level'], r['refute_reason'] or '-'))
v.sort()
for q, i_, lv, rr in v:
    print('  %s level %s %-32s %.3f' % (i_, lv, rr, q))
n = len(v)
print('  n = %d, median %.3f, within 0.9 to 1.1: %d, above 1.1: %d, below 0.9: %d' % (
    n, v[n // 2][0], sum(0.9 <= q[0] <= 1.1 for q in v), sum(q[0] > 1.1 for q in v), sum(q[0] < 0.9 for q in v)))
