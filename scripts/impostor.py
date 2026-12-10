#!/usr/bin/env python3
"""Luminous-impostor test, standard library only.
If the unseen companion were an ordinary star, it would add light, and the photocentre would move less than the
primary does. For a primary of mass m1 and a luminous companion of mass q*m1 whose G-band flux is r times the
primary's, the photocentre mass function is  f = m1*(1+q) * | q/(1+q) - r/(1+r) |^3.
Model (pinned, crude on purpose): r = q**ALPHA for one star, r = 2*(q/2)**ALPHA for two equal stars of total mass q*m1.
fmax = the largest f any such companion can produce. A row whose LOWER mass-function bound exceeds fmax cannot be
explained by that kind of luminous companion under this model."""
import csv, sys
def fmax(m1, alpha, twins=False):
    best=(0.0,0.0); q=0.01
    while q<=50.0:
        r=2*(q/2)**alpha if twins else q**alpha
        f=m1*(1+q)*abs(q/(1+q)-r/(1+r))**3
        if f>best[0]: best=(f,q)
        q*=1.002
    return best
def num(x):
    try: return float(x)
    except ValueError: return None
if __name__=='__main__':
    path=sys.argv[1] if len(sys.argv)>1 else 'raw/bh126.csv'
    w=csv.writer(sys.stdout)
    w.writerow(['id','tier','refute_reason','m1','mf_lower','fmax_single_a2.5','fmax_single_a3.5','fmax_single_a4.5','fmax_twins_a3.5','verdict_a3.5'])
    for r in csv.DictReader(open(path)):
        m1,mfl=num(r['m1']),num(r['mass_function_astro_lower'])
        if m1 is None or mfl is None: w.writerow([r['gaia_black_hole_candidate_id'],r['confidence_level'],r['refute_reason'],r['m1'],r['mass_function_astro_lower'],'','','','','not testable']); continue
        s=[fmax(m1,a)[0] for a in (2.5,3.5,4.5)]; t=fmax(m1,3.5,True)[0]
        v='survives' if mfl>max(s[1],t) else 'explained by a luminous companion'
        w.writerow([r['gaia_black_hole_candidate_id'],r['confidence_level'],r['refute_reason'],'%.4f'%m1,'%.4f'%mfl]+['%.4f'%x for x in s]+['%.4f'%t,v])
