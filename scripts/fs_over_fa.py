"""Rows of type AstroSpectroSB1: catalogue mass_function_spectro over mass_function_astro, and whether the
two catalogue intervals [lower, upper] overlap. Reads data/bh_two_body_orbit.csv (argv[1]).
For a dark companion the two should agree (the photocentre follows the primary). spectro > astro is what a
companion that emits light would do (photocentre orbit smaller than the primary's orbit)."""
import csv, sys
f = lambda r, k: float(r[k]) if r[k] else None
print('id level refute fs/fa  fs[lo,up]  fa[lo,up]  intervals')
for r in csv.DictReader(open(sys.argv[1])):
    if r['solution_type'] != 'AstroSpectroSB1': continue
    fs, fa = f(r, 'mass_function_spectro'), f(r, 'mass_function_astro')
    sl, su, al, au = (f(r, k) for k in ('mass_function_spectro_lower', 'mass_function_spectro_upper', 'mass_function_astro_lower', 'mass_function_astro_upper'))
    if None in (sl, su, al, au): rel = 'no bounds'
    elif sl > au: rel = 'SPECTRO ABOVE ASTRO'
    elif su < al: rel = 'SPECTRO BELOW ASTRO'
    else: rel = 'overlap'
    print(r['gaia_black_hole_candidate_id'][-3:], r['confidence_level'], (r['refute_reason'] or '-').replace(' ', '_'), '%.3f' % (fs / fa),
          '%.2f [%s, %s]' % (fs, sl, su), '%.2f [%s, %s]' % (fa, al, au), rel)
