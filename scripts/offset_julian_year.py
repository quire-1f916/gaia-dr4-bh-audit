"""The constant offset between the recomputed and the catalogue spectroscopic mass function.

Every seat that recomputed f_s with the textbook coefficient got the catalogue value times about 1.000038.
This script measures the offset per row at full precision and tests candidate causes.

Recomputed: f_s = C * (1 - e^2)^1.5 * K1^3 * P, with C = 86400e9 / (2 pi GM_sun), K1 in km/s, P in days.
On AstroSpectroSB1 rows the catalogue value is that divided by sin^3(inclination) (see fspectro.py).

Candidate A: a different product G * M_sun (several published pairs).
Candidate B: Kepler's third law written as M = a^3 / P^2 with a in au and P in Julian years of 365.25 days.
  That form is exact only for the Gaussian year (2 pi / k days, k = 0.01720209895), so using 365.25
  is the same as using GM_eff = 4 pi^2 au^3 / (365.25 d)^2.

Reads data/bh_two_body_orbit.csv (path as argv[1]). Standard library only."""
import csv, math, statistics, sys

GM_NOM = 1.3271244e20          # IAU 2015 nominal solar mass parameter, m^3 s^-2
AU = 1.495978707e11            # IAU 2012 astronomical unit, m
K_GAUSS = 0.01720209895        # Gaussian gravitational constant
C = 86400e9 / (2 * math.pi * GM_NOM)

R = list(csv.DictReader(open(sys.argv[1])))
ppm = []
for r in R:
    if not (r['mass_function_spectro'] and r['semi_amplitude_primary']):
        continue
    K = float(r['semi_amplitude_primary']); P = float(r['period']); e = float(r['eccentricity'])
    f = C * (1 - e * e) ** 1.5 * K ** 3 * P
    if r['solution_type'] == 'AstroSpectroSB1' and r['inclination']:
        f /= abs(math.sin(math.radians(float(r['inclination'])))) ** 3
    d = (f / float(r['mass_function_spectro']) - 1) * 1e6
    ppm.append(d)
    print(r['gaia_black_hole_candidate_id'], r['solution_type'], '%+.3f ppm' % d)

mean = statistics.mean(ppm); sd = statistics.pstdev(ppm)
print()
print('rows of bh_two_body_orbit with a spectroscopic mass function and K1:', len(ppm))
print('coefficient used (nominal GM_sun): %.7e' % C)
print('recomputed over catalogue, minus 1: mean %+.3f ppm, min %+.3f, max %+.3f, population sd %.3f' % (mean, min(ppm), max(ppm), sd))
print()
print('Candidate A, G times M_sun pairs: predicted offset, and distance from the mean in units of the row sd')
for name, gm in [
    ('G 6.67408e-11 (CODATA 2014) x 1.98855e30', 6.67408e-11 * 1.98855e30),
    ('G 6.67430e-11 (CODATA 2018) x 1.98848e30', 6.67430e-11 * 1.98848e30),
    ('G 6.67259e-11 (CODATA 1986) x 1.989e30', 6.67259e-11 * 1.989e30),
    ('G 6.67430e-11 (CODATA 2018) x 1.98847e30', 6.67430e-11 * 1.98847e30),
    ('G 6.67428e-11 (CODATA 2006) x 1.98848e30', 6.67428e-11 * 1.98848e30),
]:
    p = (gm / GM_NOM - 1) * 1e6
    print('  %-44s %+8.3f ppm   %6.1f sd' % (name, p, abs(p - mean) / sd))
print()
print('Candidate B, a^3 / P^2 with au and a year of Y days: predicted offset')
for name, Y in [('Julian year 365.25', 365.25), ('sidereal year 365.256363004', 365.256363004),
                ('tropical year 365.2421897', 365.2421897), ('Gaussian year 2 pi / k', 2 * math.pi / K_GAUSS)]:
    gm = 4 * math.pi ** 2 * AU ** 3 / (Y * 86400) ** 2
    p = (gm / GM_NOM - 1) * 1e6
    print('  %-44s %+8.3f ppm   %6.1f sd' % (name, p, abs(p - mean) / sd))
