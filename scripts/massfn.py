#!/usr/bin/env python3
"""Sub-questions 1 and 3, standard library only.
1. f = (a0 / (parallax - tentative_parallax_bias))^3 / (period/365.25)^2      [solar masses; a0, parallax in mas; period in days]
   m2_dark solves f = m2^3 / (m1 + m2)^2  (companion contributes no light).
3. The same with the corrected parallax moved by +1 and +2 parallax_error (larger parallax = nearer = smaller f),
   and with the bias term left out."""
import csv, sys
def num(x):
    try: return float(x)
    except ValueError: return None
def m2dark(f, m1):
    lo, hi = 0.0, 1e6
    for _ in range(200):
        mid = (lo+hi)/2
        if mid**3/(m1+mid)**2 < f: lo = mid
        else: hi = mid
    return lo
w = csv.writer(sys.stdout)
w.writerow(['id','tier','refute_reason','special_solution_flag','f_catalogue','f_recomputed','ratio','m1','m2_catalogue','m2_dark','f_plus1sigma','m2_dark_plus1sigma','f_plus2sigma','m2_dark_plus2sigma','f_no_bias','m2_dark_no_bias'])
F = lambda x: '' if x is None else '%.6g' % x
for r in csv.DictReader(open(sys.argv[1] if len(sys.argv) > 1 else 'raw/bh126-all.csv')):
    a,p,pe,b,P,fc,m1 = [num(r[k]) for k in ('semi_major_axis','parallax','parallax_error','tentative_parallax_bias','period','mass_function_astro','m1')]
    if None in (a,p,b,P):
        w.writerow([r['gaia_black_hole_candidate_id'],r['confidence_level'],r['refute_reason'],r['special_solution_flag'],r['mass_function_astro']]+['']*11); continue
    y = (P/365.25)**2
    f0 = (a/(p-b))**3/y; f1 = (a/(p-b+pe))**3/y; f2 = (a/(p-b+2*pe))**3/y; fn = (a/p)**3/y
    md = lambda f: m2dark(f, m1) if m1 is not None else None
    w.writerow([r['gaia_black_hole_candidate_id'],r['confidence_level'],r['refute_reason'],r['special_solution_flag'],F(fc),F(f0),F(f0/fc if fc else None),F(m1),r['m2'],F(md(f0)),F(f1),F(md(f1)),F(f2),F(md(f2)),F(fn),F(md(fn))])
