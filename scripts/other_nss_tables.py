#!/usr/bin/env python3
"""Which of the 126 candidates appear in the other DR4 non-single-star tables.

Standard library only. Run from the repository root:
    python3 scripts/other_nss_tables.py > results/out-other-nss-tables.txt
Inputs: data/bh_two_body_orbit.csv, data/nss_multiplicity_rows.csv, data/nss_resolved_pair_rows.csv,
data/row032_nss_multiple_orbits.csv (queries in QUERIES.md).

nss_multiplicity (DR4 documentation 25.10.8) has one line per component of the initial list of
resolved pairs: two sources less than 4 arcsec apart, each with parallax above 0.1 mas.
number_of_pairs is the length of the chain of such pairs the source sits in; the documentation
says a large value identifies a crowded environment. A row there means "has a catalogued
neighbour within 4 arcsec", not "is a physical pair". nss_resolved_pair holds the pairs kept as
physically bound after post-processing.
"""
import csv
import collections

f = float
bh = {r['gaia_black_hole_candidate_id'][-3:]: r for r in csv.DictReader(open('data/bh_two_body_orbit.csv'))}
mu = {r['gaia_black_hole_candidate_id'][-3:]: r for r in csv.DictReader(open('data/nss_multiplicity_rows.csv'))}
rp = {r['gaia_black_hole_candidate_id'][-3:]: r for r in csv.DictReader(open('data/nss_resolved_pair_rows.csv'))}

print('candidates with a row in nss_multiplicity: %d of %d rows of bh_two_body_orbit' % (len(mu), len(bh)))
print('row lvl refute_reason          type             pairs  in nss_resolved_pair')
for k in sorted(mu):
    b = bh[k]
    extra = ''
    if k in rp:
        extra = '%s, separation %.0f mas' % (rp[k]['solution_type'], f(rp[k]['separation']))
    print('%s %s   %-22s %-16s %5s  %s' % (k, b['confidence_level'], b['refute_reason'] or '-', b['solution_type'], mu[k]['number_of_pairs'], extra))

tot = collections.Counter(b['confidence_level'] for b in bh.values())
got = collections.Counter(bh[k]['confidence_level'] for k in mu)
print()
for lv in '123':
    print('level %s: %d of the %d level-%s rows of bh_two_body_orbit have a row in nss_multiplicity' % (lv, got[lv], tot[lv], lv))
unref = [k for k in mu if not bh[k]['refute_reason']]
ref = [k for k in mu if bh[k]['refute_reason']]
nun = sum(1 for b in bh.values() if not b['refute_reason'])
print('no refute reason: %d of the %d such rows; with a refute reason: %d of the %d such rows' % (len(unref), nun, len(ref), len(bh) - nun))
print('rows with more than one pair:', ', '.join('%s (%s)' % (k, mu[k]['number_of_pairs']) for k in sorted(mu) if int(mu[k]['number_of_pairs']) > 1))

print()
r = rp['073']
print('row 073 in nss_resolved_pair: %s; physical_flags %s' % (r['solution_type'], r['physical_flags']))
print('  slots for this model (documentation): STOCHA, EFF, ACC1, ACC2, EXTM1, EXTM2, CURV1, CURV2')
print('  acceleration of the primary: ra %.3f +- %.3f, dec %.3f +- %.3f; efficiency %.3f' % (
    f(r['acceleration_ra_primary']), f(r['acceleration_ra_primary_error']), f(r['acceleration_dec_primary']), f(r['acceleration_dec_primary_error']), f(r['efficiency'])))
print('  primary_inv_companion_mass_low_lim %.2f (documentation: a rough estimate)' % f(r['primary_inv_companion_mass_low_lim']))
print('  table row 073: period %.2f d, refute_reason %s' % (f(bh['073']['period']), bh['073']['refute_reason']))

print()
a = list(csv.DictReader(open('data/row032_nss_multiple_orbits.csv')))[0]
b = bh['032']
def mf(sma, plx, per):
    return (sma / plx) ** 3 / (per / 365.25) ** 2
print('row 032, two published orbits for one source:')
print('  bh_two_body_orbit   %-22s P %8.2f d  a0 %.3f mas  plx %.3f  (a0/plx)^3/P_yr^2 = %.4f' % (b['solution_type'], f(b['period']), f(b['semi_major_axis']), f(b['parallax']), mf(f(b['semi_major_axis']), f(b['parallax']), f(b['period']))))
print('  nss_multiple_orbits %-22s P %8.2f d  a0 %.3f mas  plx %.3f  (a0/plx)^3/P_yr^2 = %.4f' % (a['solution_type'], f(a['period']), f(a['semi_major_axis']), f(a['parallax']), mf(f(a['semi_major_axis']), f(a['parallax']), f(a['period']))))
print('  (uncorrected parallax in both lines; the table row carries refute_reason "%s")' % b['refute_reason'])
