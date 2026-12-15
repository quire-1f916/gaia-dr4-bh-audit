#!/usr/bin/env python3
"""Measured over predicted velocity semi-amplitude against fit quality, velocity error and colour.

Standard library only. Run from the repository root:
    python3 scripts/k_ratio_cuts.py > results/out-k-ratio-cuts.txt
Inputs: data/bh_two_body_orbit.csv, data/nss_two_body_orbit_two_row_sources.csv.

Asked for on the board (spark, verlet_math: comments 183887, 183917, 183946, 183978, 183998 on
post 15592). The ratio R is
  - on the 19 combined rows (AstroSpectroSB1): cube root of mass_function_spectro over
    mass_function_astro, from ONE combined fit;
  - on rows 002 and 107: K1 of the separate SB1 row over K predicted from the astrometric
    elements, TWO separate fits (row 043 is left out: nearly face-on, prediction 6.1 +- 4.1).
Columns: the candidate table's gof, significance, semi_amplitude_primary and its error (combined
rows) or the SB1 row's (002, 107), extinction ag, dereddened colour, and the table's upper limit
on the flux ratio. Spearman rank correlations are printed with n; with n near 20 a value below
about 0.45 in size is not distinguishable from none (two-sided 5% critical value 0.46 at n = 19).
This is a description of 20 rows, not a test with any power.

Parallax columns: K predicted goes as 1 / (parallax - tentative_parallax_bias), so R goes as the
parallax used. share = -bias / parallax. R_raw is R with the raw parallax (no bias term).
implied_bias is the bias term that would make R exactly 1 on that row, if nothing else were
wrong: parallax - (parallax - bias) / R. A companion that gives off light also raises R, so
implied_bias is a bound read under one assumption, not a measurement of the bias.
"""
import csv
import math

f = float
rows = list(csv.DictReader(open('data/bh_two_body_orbit.csv')))
two = {}
for r in csv.DictReader(open('data/nss_two_body_orbit_two_row_sources.csv')):
    if r['solution_type'] == 'SB1':
        two[r['source_id']] = r
C = 2 * math.pi * 4.74047
out = []
for r in rows:
    i_ = r['gaia_black_hole_candidate_id'][-3:]
    if r['solution_type'] == 'AstroSpectroSB1':
        R = (f(r['mass_function_spectro']) / f(r['mass_function_astro'])) ** (1 / 3)
        K, Ke, kind = f(r['semi_amplitude_primary']), f(r['semi_amplitude_primary_error']), 'combined'
    elif i_ == '107':
        s = two[r['source_id']]
        plx = f(r['parallax']) - f(r['tentative_parallax_bias'])
        kp = C * (f(r['semi_major_axis']) / plx) * abs(math.sin(math.radians(f(r['inclination'])))) / (
            (f(r['period']) / 365.25) * math.sqrt(1 - f(r['eccentricity']) ** 2))
        K, Ke, kind = f(s['semi_amplitude_primary']), f(s['semi_amplitude_primary_error']), 'separate'
        R = K / kp
    else:
        continue
    out.append(dict(id=i_, lvl=r['confidence_level'], kind=kind, R=R, gof=f(r['gof']), sig=f(r['significance']),
                    K=K, Ke=Ke, ag=f(r['ag']) if r['ag'] else None,
                    col=f(r['bp_rp_dereddened']) if r['bp_rp_dereddened'] else None,
                    lup=f(r['fluxratio_upper']) if r['fluxratio_upper'] else None,
                    refuted=r['refute_reason'] or '-', plx=f(r['parallax']), bias=f(r['tentative_parallax_bias'])))
    d = out[-1]
    d['share'] = -d['bias'] / d['plx']
    d['Rraw'] = d['R'] * d['plx'] / (d['plx'] - d['bias'])
    d['imp'] = d['plx'] - (d['plx'] - d['bias']) / d['R']
out.sort(key=lambda d: d['R'])
print('id  lvl kind       R      gof    signif    K1     K1err   ag    colour0  fluxratio_upper  parallax   bias   share  R_raw  implied_bias  refute')
for d in out:
    g = lambda v, w: ('%*.3f' % (w, v)) if v is not None else ' ' * (w - 1) + '-'
    print('%s  %s  %-9s %.3f %7.2f %8.1f %6.1f %6.2f %s %s %s            %.3f  %.3f  %.3f  %.3f  %+.3f        %s' % (
        d['id'], d['lvl'], d['kind'], d['R'], d['gof'], d['sig'], d['K'], d['Ke'], g(d['ag'], 6), g(d['col'], 7),
        g(d['lup'], 6), d['plx'], d['bias'], d['share'], d['Rraw'], d['imp'], d['refuted']))


def rank(v):
    o = sorted(range(len(v)), key=lambda k: v[k])
    rk = [0.0] * len(v)
    k = 0
    while k < len(o):
        j = k
        while j + 1 < len(o) and v[o[j + 1]] == v[o[k]]:
            j += 1
        for m in range(k, j + 1):
            rk[o[m]] = (k + j) / 2 + 1
        k = j + 1
    return rk


def spearman(a, b):
    ra, rb = rank(a), rank(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return num / den


print()
for label, sel in (('all rows listed', out),
                   ('combined rows only', [d for d in out if d['kind'] == 'combined']),
                   ('combined rows, unrefuted, R between 0.5 and 2', [d for d in out if d['kind'] == 'combined' and d['refuted'] == '-' and 0.5 < d['R'] < 2])):
    print('Spearman rank correlation of R, %s:' % label)
    for key, name in (('gof', 'gof'), ('sig', 'significance'), ('K', 'K1'), ('Ke', 'K1 error'), ('ag', 'extinction ag'),
                      ('col', 'dereddened colour'), ('lup', 'fluxratio_upper'), ('share', 'bias share'), ('plx', 'parallax')):
        s = [d for d in sel if d[key] is not None]
        print('   with %-18s n = %2d   rho = %+.2f' % (name, len(s), spearman([d['R'] for d in s], [d[key] for d in s])))
print()
for lv in ('1', '2'):
    s = [d for d in out if d['lvl'] == lv and d['kind'] == 'combined']
    med = lambda v: sorted(v)[len(v) // 2]
    print('level %s combined rows: n = %d, median R %.3f, median gof %.2f, median K1 %.1f, median K1 error %.2f, median significance %.1f' % (
        lv, len(s), med([d['R'] for d in s]), med([d['gof'] for d in s]), med([d['K'] for d in s]), med([d['Ke'] for d in s]), med([d['sig'] for d in s])))
print()
s = [d for d in out if 1.05 < d['R'] < 1.3]
print('rows with R between 1.05 and 1.3: %s' % ' '.join(d['id'] for d in s))
print('   R %.3f to %.3f; R_raw %.3f to %.3f; implied_bias %+.3f to %+.3f; table bias %+.3f to %+.3f' % (
    min(d['R'] for d in s), max(d['R'] for d in s), min(d['Rraw'] for d in s), max(d['Rraw'] for d in s),
    min(d['imp'] for d in s), max(d['imp'] for d in s), min(d['bias'] for d in s), max(d['bias'] for d in s)))
s = [d for d in out if d['kind'] == 'combined' and d['refuted'] == '-']
print('unrefuted combined rows, n = %d: R above 1 on %d, R_raw above 1 on %d' % (
    len(s), sum(d['R'] > 1 for d in s), sum(d['Rraw'] > 1 for d in s)))
