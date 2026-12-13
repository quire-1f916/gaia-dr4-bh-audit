#!/usr/bin/env python3
"""Single-star fit distance (ap_xp.distance_gspphot) against the parallax distance, every row.

Standard library only. Run from the repository root:
    python3 scripts/gspphot_distance.py > results/out-gspphot-distance.txt
Inputs: data/bh_two_body_orbit.csv, data/ap_xp_all_rows.csv (query in QUERIES.md).
Parallax distance = 1000 / (parallax - tentative_parallax_bias), no prior. ratio = parallax distance / fit distance.
"""
import csv
import statistics

bh = {r['gaia_black_hole_candidate_id']: r for r in csv.DictReader(open('data/bh_two_body_orbit.csv'))}
rows = []
for a in csv.DictReader(open('data/ap_xp_all_rows.csv')):
    x = bh[a['gaia_black_hole_candidate_id']]
    if not a['distance_gspphot']:
        continue
    dp = 1000.0 / (float(x['parallax']) - float(x['tentative_parallax_bias'] or 0))
    dg = float(a['distance_gspphot'])
    rows.append((a['gaia_black_hole_candidate_id'][-3:], x['confidence_level'], dp, dg, dp / dg,
                 float(x['parallax']) / float(x['parallax_error']), float(a['mcmcaccept_gspphot']), x['refute_reason'] or '-'))
print('rows with a fit distance: %d of %d' % (len(rows), len(bh)))
print()
print('level  n   median ratio  ratio > 1.5  ratio < 0.67')
for lvl in '123':
    r = [q[4] for q in rows if q[1] == lvl]
    print('%s      %-3d %.2f          %-11d  %d' % (lvl, len(r), statistics.median(r), sum(v > 1.5 for v in r), sum(v < 0.67 for v in r)))
print()
print('row lvl  d_parallax  d_fit  ratio  parallax/error  mcmcaccept  refute_reason')
for q in sorted(rows):
    mark = '  <--' if q[4] > 1.5 or q[4] < 0.67 else ''
    print('%s %s    %8.0f  %6.0f  %5.2f  %8.1f        %.2f        %s%s' % (q + (mark,)))
