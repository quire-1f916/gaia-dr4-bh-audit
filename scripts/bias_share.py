#!/usr/bin/env python3
"""How much of each row's parallax is the tentative bias term, and what removing it does.
For every row of data/bh_two_body_orbit.csv:
  share      = tentative_parallax_bias / parallax
  bias_sigma = |tentative_parallax_bias| / parallax_error
  f_factor   = ((parallax - bias) / parallax)^3
               = (astrometric mass function with the raw parallax) / (the same with parallax - bias);
               the mass function goes as (a / parallax_used)^3, so this is exact whatever a and P are.
Usage: python3 scripts/bias_share.py > results/out-bias-share.csv   (standard library only)
"""
import csv, sys
w = csv.writer(sys.stdout)
w.writerow(['id', 'level', 'parallax', 'parallax_error', 'tentative_parallax_bias', 'share', 'bias_sigma', 'f_factor'])
for x in csv.DictReader(open('data/bh_two_body_orbit.csv')):
    p, pe, b = float(x['parallax']), float(x['parallax_error']), x['tentative_parallax_bias']
    if b == '':
        w.writerow([x['gaia_black_hole_candidate_id'], x['confidence_level'], p, pe, '', '', '', '']); continue
    b = float(b)
    w.writerow([x['gaia_black_hole_candidate_id'], x['confidence_level'], p, pe, b,
                '%.4f' % (b / p), '%.3f' % (abs(b) / pe), '%.4f' % (((p - b) / p) ** 3)])
