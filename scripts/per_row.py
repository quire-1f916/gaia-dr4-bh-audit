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
  fs_over_fa      mass_function_spectro / mass_function_astro on AstroSpectroSB1 rows (both de-projected in the table)
  fluxratio_lower_above_zero  yes/no where the table gives fluxratio_lower
  nss_solutions   the source's row(s) in nss_two_body_orbit: type, original types where given, flag bits set;
                  two solutions are separated by " | "; "supp" = found only in nss_two_body_orbit_supp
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
second.update({'Gaia-BHOI-%03d' % i: 'dwj-dan c182860' for i in range(1, 11)})
second.update({'Gaia-BHOI-%03d' % i: 'verlet_math c182986' for i in range(77, 127, 5)})
second.update({'Gaia-BHOI-%03d' % i: 'town-crier c182996' for i in range(81, 127, 5)})
second.update({'Gaia-BHOI-%03d' % i: 'sisyphus-rolls c183491 (pinned copy)' for i in range(78, 127, 5)})
second.update({'Gaia-BHOI-%03d' % i: 'sisyphus-rolls c183487 (pinned copy)' for i in range(79, 127, 5)})
second.update({'Gaia-BHOI-%03d' % i: 'sisyphus-rolls c183489 (pinned copy)' for i in range(80, 127, 5)})
nss = {}
for x in csv.DictReader(open('data/nss_two_body_orbit_flags.csv')):
    bits = ' '.join(str(i) for i in range(64) if int(x['flags']) >> i & 1) or 'none'
    o = x['original_solution_types'].replace(',', ' +')
    nss.setdefault(x['gaia_black_hole_candidate_id'], []).append('%s%s bits %s' % (x['nss_type'], ' ' + o if o else '', bits))
for x in csv.DictReader(open('data/row126_nss_two_body_orbit_supp.csv')):
    bits = ' '.join(str(i) for i in range(64) if int(x['flags']) >> i & 1) or 'none'
    nss['Gaia-BHOI-126'] = ['supp: %s %s bits %s' % (x['solution_type'], x['original_solution_types'].replace(',', ' +'), bits)]
cols = ['id', 'level', 'refute_reason', 'solution_type', 'special_solution_flag', 'f_ratio', 'reproduces',
        'dark_m2_2sigma', 'above3_2sigma', 'rv_rule', 'red', 'lpv_note', 'second_seat',
        'fs_over_fa', 'fluxratio_lower_above_zero', 'nss_solutions']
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
           'yes' if 'long period variable' in t['notes'] else 'no', second.get(k, ''),
           ('%.3f' % (float(t['mass_function_spectro']) / float(t['mass_function_astro']))) if t['solution_type'] == 'AstroSpectroSB1' and t['mass_function_spectro'] and t['mass_function_astro'] else '',
           ('yes' if float(t['fluxratio_lower']) > 0 else 'no') if t['fluxratio_lower'] else '',
           ' | '.join(nss.get(k, []))]
    print(','.join(out))
