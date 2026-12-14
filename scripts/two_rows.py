#!/usr/bin/env python3
"""The eight candidate sources that have two rows in nss_two_body_orbit.

Standard library only. Run from the repository root:
    python3 scripts/two_rows.py > results/out-two-rows.txt
Inputs: data/bh_two_body_orbit.csv, data/nss_two_body_orbit_two_row_sources.csv (query in QUERIES.md).

Each of these sources has one astrometric row (Orbital) and one spectroscopic row (SB1 or
EclipsingSpectroSB1) that were NOT combined into one solution. The spectroscopic row is its
own fit: its period is fitted to the velocities, not taken from the astrometry.

Step 1: do the two rows give the same period? Difference over the two errors combined.
Step 2, only where they do: if the companion is dark, the candidate table's astrometric
elements predict the visible star's velocity semi-amplitude
    K_pred [km/s] = 2 pi 4.74047 (a0 / plx) sin(i) / (P_yr sqrt(1 - e^2)),  plx = parallax - tentative_parallax_bias
with an error from a0, parallax and inclination only (first order, uncorrelated; period and
eccentricity errors left out), as in scripts/lia_check.py. Compare with K1 of the
spectroscopic row. K1 above K_pred means the photocentre moves less than the star does,
which is what light from the companion produces.
The same comparison is printed with the raw parallax, because K_pred scales as 1/parallax and
the bias term is large on some rows. The spectroscopic mass function is
    f = 1.0361e-7 K1^3 P (1 - e^2)^1.5  [Msun; K1 in km/s, P in days], from the SB1 row alone.
"""
import csv
import math

f = float
bh = {r['source_id']: r for r in csv.DictReader(open('data/bh_two_body_orbit.csv'))}
by = {}
for r in csv.DictReader(open('data/nss_two_body_orbit_two_row_sources.csv')):
    by.setdefault(r['source_id'], []).append(r)
out = []
for sid, v in by.items():
    x = bh[sid]
    ast = [r for r in v if r['solution_type'] == 'Orbital'][0]
    spe = [r for r in v if r['solution_type'] != 'Orbital'][0]
    Pa, Pae, Ps = f(ast['period']), f(ast['period_error']), f(spe['period'])
    Pse = f(spe['period_error']) if spe['period_error'] else None
    line = '%s lvl %s  table type %-15s  astrometric P %9.3f +- %6.3f   %-19s P %9.3f +- %-6s' % (
        x['gaia_black_hole_candidate_id'][-3:], x['confidence_level'], x['solution_type'], Pa, Pae,
        spe['solution_type'], Ps, ('%.3f' % Pse) if Pse is not None else 'none')
    if Pse is not None:
        d = abs(Pa - Ps) / math.hypot(Pae, Pse)
        line += '  period diff/sigma %6.1f' % d
    else:
        d = None
        line += '  period ratio %.1f' % (Pa / Ps)
    same = d is not None and d < 3
    if same and not x['semi_major_axis']:
        line += '\n      the candidate table has no astrometric elements for this row (its type is %s); no K_pred' % x['solution_type']
    elif same:
        a, ae = f(x['semi_major_axis']), f(x['semi_major_axis_error'])
        p, pe = f(x['parallax']) - f(x['tentative_parallax_bias'] or 0), f(x['parallax_error'])
        i, ie = math.radians(f(x['inclination'])), math.radians(f(x['inclination_error']))
        P, e = f(x['period']), f(x['eccentricity'])
        kp = 2 * math.pi * 4.74047 * (a / p) * abs(math.sin(i)) / ((P / 365.25) * math.sqrt(1 - e * e))
        kpe = kp * math.sqrt((ae / a) ** 2 + (pe / p) ** 2 + (ie / abs(math.tan(i))) ** 2)
        k, ke = f(spe['semi_amplitude_primary']), f(spe['semi_amplitude_primary_error'])
        kraw = kp * p / f(x['parallax'])
        kraw_e = kraw * math.sqrt((ae / a) ** 2 + (pe / f(x['parallax'])) ** 2 + (ie / abs(math.tan(i))) ** 2)
        es = f(spe['eccentricity'])
        fs = 1.0361e-7 * k ** 3 * Ps * (1 - es * es) ** 1.5
        fa = x['mass_function_astro']
        line += '\n      table P %.2f  i %.1f +- %.1f deg   K_pred %5.1f +- %4.1f   K1 spectroscopic %5.1f +- %4.1f   ratio %.2f   diff/sigma %+.1f' % (
            P, f(x['inclination']), f(x['inclination_error']), kp, kpe, k, ke, k / kp, (k - kp) / math.hypot(kpe, ke))
    if same and x['semi_major_axis']:
        line += '\n      with the raw parallax (no bias term): K_pred %5.1f +- %4.1f   ratio %.2f   diff/sigma %+.1f' % (
            kraw, kraw_e, k / kraw, (k - kraw) / math.hypot(kraw_e, ke))
        line += '\n      spectroscopic mass function from the SB1 row %.2f Msun; table mass_function_astro %s, times sin^3 i = %.2f' % (
            fs, fa[:5], f(fa) * abs(math.sin(i)) ** 3)
    line += '\n      refute_reason: %s' % (x['refute_reason'] or '-')
    out.append((x['gaia_black_hole_candidate_id'], line))
for _, line in sorted(out):
    print(line)
