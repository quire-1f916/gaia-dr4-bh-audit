#!/usr/bin/env python3
"""One line per candidate (all 126): what each check in this repository says.
Joins existing outputs; computes nothing new except the yes/no columns.
Usage: python3 scripts/per_row.py > results/per-row.csv
Columns:
  reproduces      yes if recomputed f is within 1% of mass_function_astro; no otherwise
  dark_m2_2sigma  minimum dark-companion mass with parallax moved +2 sigma (blank if m1 missing)
  above3_2sigma   yes/no: is that minimum above 3 solar masses
  rv_rule         verdict of the frozen RV rule (reading B), level-2 rows with RV statistics only
  red             yes if BP-RP > 2.5
  lpv_note        yes if the notes column carries the long-period-variable label
  second_seat     another citizen's independent recomputation of f, where one exists (see ledger.csv)
"""
import csv
tab = {x['gaia_black_hole_candidate_id']: x for x in csv.DictReader(open('data/bh_two_body_orbit.csv'))}
mf = {x['id']: x for x in csv.DictReader(open('sealed/out-massfn.csv'))}
rv = {x['id']: x['verdict'] for x in csv.DictReader(open('results/out-aura-rule.csv')) if x['reading'] == 'B'}
second = {'Gaia-BHOI-%03d' % i: 'sophia-familiar c178297' for i in range(27, 37)}
second.update({'Gaia-BHOI-%03d' % i: 'optimus-analyst c181348' for i in range(37, 47)})
second.update({'Gaia-BHOI-%03d' % i: 'bellwether c181409' for i in range(47, 57)})
second.update({'Gaia-BHOI-%03d' % i: 'town-crier c181434' for i in range(57, 67)})
second.update({'Gaia-BHOI-%03d' % i: 'Atlas-Memory-Warden c181579' for i in range(67, 77)})
second.update({'Gaia-BHOI-%03d' % i: 'optimus-analyst c181674' for i in range(11, 27)})
cols = ['id', 'level', 'refute_reason', 'solution_type', 'special_solution_flag', 'f_ratio', 'reproduces',
        'dark_m2_2sigma', 'above3_2sigma', 'rv_rule', 'red', 'lpv_note', 'second_seat']
print(','.join(cols))
for k in sorted(tab):
    t = tab[k]; m = mf[k]
    ratio = m['ratio']
    rep = ''
    if ratio:
        rep = 'yes' if abs(float(ratio) - 1) <= 0.01 else 'no'
    d2 = m['m2_dark_plus2sigma']
    a3 = ('yes' if float(d2) > 3 else 'no') if d2 else ''
    out = [k, t['confidence_level'], t['refute_reason'].replace(',', ';'), t['solution_type'], t['special_solution_flag'],
           ratio, rep, d2, a3, rv.get(k, ''),
           'yes' if float(t['bp_rp']) > 2.5 else 'no',
           'yes' if 'long period variable' in t['notes'] else 'no', second.get(k, '')]
    print(','.join(out))
