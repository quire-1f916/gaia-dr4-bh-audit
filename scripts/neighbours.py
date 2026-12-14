#!/usr/bin/env python3
"""Count catalogued gaia_source neighbours within 4, 2 and 1 arcsec of each candidate.
Reads data/bh_two_body_orbit.csv and data/neighbours_4arcsec_all_rows.csv (one cone query per row, see QUERIES.md).
Usage: python3 scripts/neighbours.py > results/out-neighbours.csv   (standard library only)
"""
import csv, sys, collections
T = {r['gaia_black_hole_candidate_id']: r for r in csv.DictReader(open('data/bh_two_body_orbit.csv'))}
N = collections.defaultdict(list)
for r in csv.DictReader(open('data/neighbours_4arcsec_all_rows.csv')):
    i = r['gaia_black_hole_candidate_id']
    if r['source_id'] != T[i]['source_id']:
        N[i].append((float(r['sep_arcsec']), r['phot_g_mean_mag']))
w = csv.writer(sys.stdout)
w.writerow(['id', 'level', 'refute_reason', 'g_mag', 'n_within_4', 'n_within_2', 'n_within_1', 'nearest_arcsec', 'nearest_g_mag'])
for i, r in T.items():
    v = sorted(N.get(i, []))
    w.writerow([i, r['confidence_level'], r['refute_reason'], r['phot_g_mean_mag'], len(v), sum(s < 2 for s, _ in v),
                sum(s < 1 for s, _ in v), '%.3f' % v[0][0] if v else '', v[0][1] if v else ''])
