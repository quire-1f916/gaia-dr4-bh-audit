"""Spectroscopic mass function, recomputed for every row of gaiadr4.bh_two_body_orbit that carries one.
f_s = 1.036149e-7 * (1 - e^2)^1.5 * K1^3 * P     [solar masses; K1 = semi_amplitude_primary in km/s; P = period in days]
On rows with an inclination (AstroSpectroSB1) a second ratio is printed with f_s divided by sin(inclination)^3.
Reads data/bh_two_body_orbit.csv (path as argv[1]); prints id, solution_type, level, recomputed / catalogue."""
import csv, math, sys
R = list(csv.DictReader(open(sys.argv[1])))
n = 0; out = {}; dep = []
for r in R:
    if not (r['mass_function_spectro'] and r['semi_amplitude_primary']):
        continue
    K = float(r['semi_amplitude_primary']); P = float(r['period']); e = float(r['eccentricity'])
    q = 1.036149e-7 * (1 - e * e) ** 1.5 * K ** 3 * P / float(r['mass_function_spectro'])
    n += 1
    out.setdefault(r['solution_type'], []).append(q)
    extra = ''
    if r['solution_type'] == 'AstroSpectroSB1' and r['inclination']:
        q2 = q / abs(math.sin(math.radians(float(r['inclination'])))) ** 3
        dep.append(q2)
        extra = '  divided by sin^3 i: %.5f' % q2
    print(r['gaia_black_hole_candidate_id'], r['solution_type'], r['confidence_level'], '%.5f' % q, 'within 1%' if abs(q - 1) <= 0.01 else 'OUTSIDE 1%', extra)
print('rows with a spectroscopic mass function:', n)
print('rows with mass_function_spectro but no semi_amplitude_primary:', sum(1 for r in R if r['mass_function_spectro'] and not r['semi_amplitude_primary']))
for k, v in sorted(out.items()):
    print(k, 'rows', len(v), 'within 1%:', sum(1 for q in v if abs(q - 1) <= 0.01), 'min ratio %.4f max ratio %.4f' % (min(v), max(v)))
print('AstroSpectroSB1 after dividing by sin^3 i: rows', len(dep), 'within 1%:', sum(1 for q in dep if abs(q - 1) <= 0.01), 'min ratio %.5f max ratio %.5f' % (min(dep), max(dep)))
