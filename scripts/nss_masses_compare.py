#!/usr/bin/env python3
"""Compare the mass columns of bh_two_body_orbit with nss_masses, row by row.

Standard library only. Run from the repository root:
    python3 scripts/nss_masses_compare.py > results/out-nss-masses.txt
Inputs: data/bh_two_body_orbit.csv, data/nss_masses_all_rows.csv (query in QUERIES.md).
"""
import csv
from collections import Counter, defaultdict

COLS = ['m1', 'm1_lower', 'm1_upper', 'm2', 'm2_lower', 'm2_upper',
        'fluxratio', 'fluxratio_lower', 'fluxratio_upper', 'combination_method', 'm1_ref']


def same(a, c):
    if a == c:
        return True
    try:
        return abs(float(a) - float(c)) <= 1e-6 * max(1.0, abs(float(a)))
    except ValueError:
        return False


bh = {r['gaia_black_hole_candidate_id']: r for r in csv.DictReader(open('data/bh_two_body_orbit.csv'))}
nm = defaultdict(list)
for r in csv.DictReader(open('data/nss_masses_all_rows.csv')):
    nm[r['gaia_black_hole_candidate_id']].append(r)

n_rows = sum(len(v) for v in nm.values())
print('candidate rows: %d; with at least one nss_masses row: %d; nss_masses rows: %d' % (len(bh), len(nm), n_rows))
print('two nss_masses rows:', ' '.join(k[-3:] for k in sorted(nm) if len(nm[k]) > 1))
print()
print('no nss_masses row (row, level, m2_ref, m1_ref):')
for k in sorted(bh):
    if k not in nm:
        print('  %s  %s  %-10s %s' % (k[-3:], bh[k]['confidence_level'], bh[k]['m2_ref'] or '-', bh[k]['m1_ref'] or '-'))
print()

tally = Counter()
changed = []
for k in sorted(nm):
    best = None
    for r in nm[k]:
        d = [c for c in COLS if not same(bh[k][c], r[c])]
        if best is None or len(d) < len(best[0]):
            best = (d, r)
    tally[(bh[k]['m2_ref'], 'identical' if not best[0] else 'differs')] += 1
    if best[0]:
        changed.append((k, best))
print('eleven columns compared (%s), closest nss_masses row where there are two:' % ', '.join(COLS))
for key in sorted(tally):
    print('  m2_ref %-10s %-9s %d' % (key[0], key[1], tally[key]))
print()
print('rows that differ (row, level, method in nss_masses; then column: table <- nss_masses):')
for k, (d, r) in changed:
    print('  %s  L%s  %s' % (k[-3:], bh[k]['confidence_level'], r['combination_method']))
    for c in d:
        print('      %-10s %-12s <- %s' % (c, bh[k][c] or '(empty)', r[c] or '(empty)'))
print()

print('ORBITAL_M1 rows by tested flux-ratio range (level, refuted or not):')
cls_rows = defaultdict(list)
tab = Counter()
for k in sorted(nm):
    for r in nm[k]:
        if r['combination_method'] != 'ORBITAL_M1':
            continue
        lo, up = r['fluxratio_lower'], r['fluxratio_upper']
        if (lo, up) == ('0.0', '0.0'):
            c = 'lower 0, upper 0'
        elif lo == '0.0' and up:
            c = 'lower 0, upper above 0'
        elif lo == '0.0':
            c = 'lower 0, no upper'
        elif lo:
            c = 'lower above 0, no upper'
        else:
            c = 'neither'
        ref = 'refuted' if bh[k]['refute_reason'] else 'unrefuted'
        tab[(c, bh[k]['confidence_level'], ref)] += 1
        cls_rows[c].append((k[-3:], lo, up, r['m2_lower'], r['m2_upper'], r['m1_ref']))
for key in sorted(tab):
    print('  %-24s L%s %-9s %d' % (key[0], key[1], key[2], tab[key]))
for c in sorted(cls_rows):
    if c == 'lower 0, upper 0':
        continue
    print('  %s:' % c)
    for row in cls_rows[c]:
        print('     %s  lower %-5s upper %-5s m2_lower %-12s m2_upper %-12s %s' % tuple(x or '-' for x in row))
print()
print('combination_method over all nss_masses rows:')
for m, n in Counter(r['combination_method'] for v in nm.values() for r in v).most_common():
    print('  %-24s %d' % (m, n))
