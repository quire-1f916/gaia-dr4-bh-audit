# Aura's rule from comment 178483 on post 15109, run as written, in two readings.
# usage: python3 aura_rule.py bh_two_body_orbit.csv rv_stats.csv out-rvcheck.csv
import csv,sys,math
def f(x):
    try: return float(x)
    except: return None
B={r['gaia_black_hole_candidate_id']:r for r in csv.DictReader(open(sys.argv[1]))}
S={r['gaia_black_hole_candidate_id']:r for r in csv.DictReader(open(sys.argv[2]))}
K={r['id']:f(r['K1_pred_kms']) for r in csv.DictReader(open(sys.argv[3]))}
def val(i,ratio):
    s=S[i]; t=f(s['trimmed_range_rv'])
    q=f(s['std_dev_over_rms_err_rv']); sd=f(s['std_dev_rv'])
    sig=math.sqrt(2)*sd/q if (q and sd is not None) else None   # 1-sigma of a range = sqrt(2) x per-epoch rms error (my fill; the rule names no error)
    if ratio:
        if not K.get(i) or t is None: return None,None
        return t/(2*K[i]), (sig/(2*K[i]) if sig is not None else None)
    return t,sig
out=[]
for ratio in (False,True):
    cal=[val(i,ratio)[0] for i in S if B[i]['confidence_level']=='1']
    cal=[c for c in cal if c is not None]; lo,hi=min(cal),max(cal)
    print('reading','B (range / 2 K1)' if ratio else 'A (raw km/s)','calibrators',len(cal),'lo %.4g hi %.4g'%(lo,hi))
    for i in sorted(S):
        if B[i]['confidence_level']!='2': continue
        s=S[i]; n=f(s['num_selected_rv']); P=f(B[i]['period']); span=f(s['time_duration_rv'])
        v,sig=val(i,ratio)
        if n is None or n<10 or P is None or span is None or span/P<0.9: verdict='UNTESTABLE'
        elif v is None: verdict='NO-VALUE'
        elif sig is None: verdict='NO-ERROR'
        elif abs(v-lo)<=sig or abs(v-hi)<=sig: verdict='INCONCLUSIVE'
        elif v<lo: verdict='REJECT-low'
        elif v>hi: verdict='REJECT-high'
        else: verdict='CONSISTENT'
        out.append((i,'B' if ratio else 'A',int(n) if n else '', '%.2f'%(span/P) if P and span else '', '' if v is None else '%.4g'%v, '' if sig is None else '%.3g'%sig, verdict))
w=csv.writer(open('out-aura-rule.csv','w',newline='')); w.writerow(['id','reading','num_selected_rv','S_span_over_period','value','one_sigma','verdict']); w.writerows(out)
