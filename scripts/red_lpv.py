#!/usr/bin/env python3
"""Count very red rows (BP-RP > 2.5) and rows whose notes column carries the
long-period-variable label, per confidence level.
Usage: python3 scripts/red_lpv.py data/bh_two_body_orbit.csv
"""
import csv, sys
from collections import Counter
rows = list(csv.DictReader(open(sys.argv[1])))
tot = Counter(); red = Counter(); lpv = Counter(); both = Counter()
for x in rows:
    lv = x['confidence_level']; tot[lv] += 1
    r = float(x['bp_rp']) > 2.5
    v = 'long period variable' in x['notes']
    red[lv] += r; lpv[lv] += v; both[lv] += (r and v)
print('level,rows,red,lpv_note,red_and_lpv_note')
for lv in sorted(tot):
    print(','.join(str(k) for k in (lv, tot[lv], red[lv], lpv[lv], both[lv])))
