#!/usr/bin/env python3
"""Astrometric mass function with and without tentative_parallax_bias, rows that have semi_major_axis only.
f_corr = (a0 / (parallax - bias))^3 / (P/365.25)^2 ; f_raw = (a0 / parallax)^3 / (P/365.25)^2
Usage (from the repo root): python3 scripts/bias_raw_f.py > results/out-bias-raw-f.txt   (standard library only)
"""
import csv
rows = list(csv.DictReader(open('data/bh_two_body_orbit.csv')))
have, none = [], []
for x in rows:
    n = x['gaia_black_hole_candidate_id'][-3:]
    if x['semi_major_axis'] == '':
        none.append((n, x['solution_type'], ((float(x['parallax']) - float(x['tentative_parallax_bias'])) / float(x['parallax'])) ** 3))
        continue
    a, p, b, P = float(x['semi_major_axis']), float(x['parallax']), float(x['tentative_parallax_bias']), float(x['period'])
    y = (P / 365.25) ** 2
    fc, fr = (a / (p - b)) ** 3 / y, (a / p) ** 3 / y
    have.append((n, x['solution_type'], x['confidence_level'], b / p, fc, fr, fr / fc, x['mass_function_astro']))
print('rows in table: %d; with semi_major_axis: %d; without: %d' % (len(rows), len(have), len(none)))
print('rows without semi_major_axis (no astrometric mass function), with the factor the formula would give:')
for n, t, k in none: print('  %s %-16s %.4f' % (n, t, k))
print('among the %d rows with semi_major_axis: raw/corrected > 1.5 on %d, > 2 on %d' % (
    len(have), sum(1 for h in have if h[6] > 1.5), sum(1 for h in have if h[6] > 2)))
print('over all %d rows by the formula alone: > 1.5 on %d, > 2 on %d' % (len(rows),
    sum(1 for h in have if h[6] > 1.5) + sum(1 for q in none if q[2] > 1.5),
    sum(1 for h in have if h[6] > 2) + sum(1 for q in none if q[2] > 2)))
top = max(have, key=lambda h: h[6])
print('largest among rows with semi_major_axis: %.4f on row %s' % (top[6], top[0]))
print('bias more than 30%% of parallax, rows with semi_major_axis: %s' % ' '.join(h[0] for h in have if abs(h[3]) > 0.30))
print('bias more than 30%% of parallax, rows without: %s' % ' '.join(
    x['gaia_black_hole_candidate_id'][-3:] for x in rows
    if x['semi_major_axis'] == '' and abs(float(x['tentative_parallax_bias']) / float(x['parallax'])) > 0.30))
print('row type level share f_corrected f_raw ratio table_mass_function_astro')
for h in have:
    if h[6] > 2 or abs(h[3]) > 0.30:
        print('%s %-16s %s %.4f %.8f %.8f %.8f %s' % h)
