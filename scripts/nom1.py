# rows of bh_two_body_orbit with no m1: dark-companion mass over a range of assumed m1
# usage: python3 nom1.py raw/bh126-all.csv out-nom1.csv
import csv, sys
def m2dark(f, m1):
    lo, hi = 0.0, 1e4
    for _ in range(200):
        mid = (lo+hi)/2
        if mid**3/(m1+mid)**2 < f: lo = mid
        else: hi = mid
    return (lo+hi)/2
GRID = [0.5, 1.0, 2.0, 4.0, 8.0]
rows = list(csv.DictReader(open(sys.argv[1])))
out = csv.writer(open(sys.argv[2], 'w'))
out.writerow(['name','confidence_level','refute_reason','solution_type','period','f_recomputed','f_catalogue','m1_ref','m2_ref','m2_cat','bp_rp','abs_g_mag','abs_g_mag_dereddened','bp_rp_dereddened','notes'] + ['m2_dark_at_m1_%g' % g for g in GRID] + ['m1_needed_for_m2_3'])
n = 0
for r in rows:
    if r['m1'].strip(): continue
    n += 1
    plx = float(r['parallax']) - float(r['tentative_parallax_bias'] or 0)
    f = (float(r['semi_major_axis'])/plx)**3/(float(r['period'])/365.25)**2
    # m1 at which a dark companion is exactly 3 Msun: 27/(m1+3)^2 = f
    m1need = (27.0/f)**0.5 - 3.0
    line = [r['gaia_black_hole_candidate_id'] + ' ' + r['gaia_black_hole_name'], r['confidence_level'], r['refute_reason'], r['solution_type'], r['period'], '%.4f' % f, r['mass_function_astro'], r['m1_ref'], r['m2_ref'], r['m2'], r['bp_rp'], r['abs_g_mag'], r['abs_g_mag_dereddened'], r['bp_rp_dereddened'], r['notes']] + ['%.3f' % m2dark(f, g) for g in GRID] + ['%.2f' % m1need]
    out.writerow(line); print(line)
print(n, 'rows with blank m1')
