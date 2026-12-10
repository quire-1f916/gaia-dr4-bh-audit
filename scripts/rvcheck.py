#!/usr/bin/env python3
"""Radial-velocity consistency, standard library only.
If the companion is dark, the visible star's own orbit equals the photocentre orbit, so the published astrometric
elements predict its radial-velocity semi-amplitude:
    K1 [km/s] = 2*pi * 4.74047 * (a0/plx_corr) * sin(i) / (P_yr * sqrt(1-e^2)),   plx_corr = parallax - tentative_parallax_bias
Gaia's source table gives radial_velocity_error and rv_nb_transits. Following the DR3 convention for the error on
a median, the per-transit scatter is about  sigma = sqrt(max(err^2 - 0.11^2, 0) * 2*N/pi).
A circular orbit sampled evenly has scatter K1/sqrt(2). ratio = sigma / (K1/sqrt(2))."""
import csv, math, sys
def num(x):
    try: return float(x)
    except ValueError: return None
rv={r['gaia_black_hole_candidate_id']:r for r in csv.DictReader(open('raw/rv-source.csv'))}
w=csv.writer(sys.stdout)
w.writerow(['id','tier','refute_reason','solution_type','period_d','K1_pred_kms','K1_published_kms','rv_error','rv_nb_transits','sigma_obs_kms','ratio_obs_over_pred'])
for r in csv.DictReader(open('raw/bh126-all.csv')):
    a,p,b,P,e,i=[num(r[k]) for k in ('semi_major_axis','parallax','tentative_parallax_bias','period','eccentricity','inclination')]
    g=rv[r['gaia_black_hole_candidate_id']]; err,n=num(g['radial_velocity_error']),num(g['rv_nb_transits'])
    K=None
    if None not in (a,p,b,P,e,i): K=2*math.pi*4.74047*(a/(p-b))*abs(math.sin(math.radians(i)))/((P/365.25)*math.sqrt(1-e*e))
    sig=None
    if err is not None and n: sig=math.sqrt(max(err*err-0.11**2,0)*2*n/math.pi)
    ratio=sig/(K/math.sqrt(2)) if (K and sig is not None) else None
    fmt=lambda x,d=3: '' if x is None else ('%.'+str(d)+'f')%x
    w.writerow([r['gaia_black_hole_candidate_id'],r['confidence_level'],r['refute_reason'],r['solution_type'],fmt(P,2),fmt(K),r['semi_amplitude_primary'],g['radial_velocity_error'],g['rv_nb_transits'],fmt(sig),fmt(ratio)])
