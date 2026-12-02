"""Recompute the report's numbers from raw records and check that the report text contains them."""
import csv,json,glob,re,statistics as st,html,sys,collections
t=open(sys.argv[1]).read(); t=re.sub(r'<style.*?</style>|<script.*?</script>|data:[^"]*','',t,flags=re.S); txt=html.unescape(re.sub(r'<[^>]+>',' ',t)).replace(' ',' '); txt=re.sub(r'\s+',' ',txt); comp=txt.replace(' ','')
ok=bad=0
def has(s,why=''):
    global ok,bad
    if s.replace(' ','') in comp: ok+=1
    else: bad+=1; print('MISSING',s,why)
R=list(csv.DictReader(open('disassembly_repair_v7_4/analysis/evaluation_runs.csv'))); C={k:[r for r in R if r['condition']==k] for k in set(r['condition'] for r in R)}
w=lambda k:[int(r['wasted_checks']) for r in C[k]]
keys=['a1/A/none','a1/B/S5','a1/C/S5','a2/B/S5+note','a2/C/S5+note']
print('medians',[st.median(w(k)) for k in keys],'zero',[sum(x==0 for x in w(k)) for k in keys],'succ',[sum(r['success']=='True' for r in C[k]) for k in keys])
for k,n in zip(keys,('10','6','8','0','0')): assert st.median(w(k))==float(n); has(f'중앙값 {n}회')
cads=sorted(set(r['case_id'] for r in R)); mean=lambda c,k: st.mean(int(r['wasted_checks']) for r in C[k] if r['case_id']==c)
def cmp(a,b):
    d=[mean(c,b)-mean(c,a) for c in cads]; return sum(x<0 for x in d),sum(x>0 for x in d),sum(x==0 for x in d),st.median(d)
print('A->B',cmp(keys[0],keys[1]),'B->C',cmp(keys[1],keys[2]),'B1->2',cmp(keys[1],keys[3]),'C1->2',cmp(keys[2],keys[4]))
assert cmp(keys[0],keys[1])[:3]==(8,4,0) and cmp(keys[1],keys[2])[:3]==(4,7,1) and cmp(keys[1],keys[3])[:3]==(10,0,2) and cmp(keys[2],keys[4])[:3]==(11,0,1)
for k in keys:
    m=st.median(float(r['total_tokens']) for r in C[k]); has(f'{m:,.1f}' if m%1 else f'{m:,.0f}','token')
    e=st.median(float(r['elapsed_seconds']) for r in C[k]); print(k,'sec',e,st.median(float(r['model_seconds']) for r in C[k]),st.median(float(r['other_seconds']) for r in C[k]),'calls',st.median(int(r['llm_calls']) for r in C[k]))
# v7.3 tables
Q=[r for r in csv.DictReader(open('disassembly_repair_v7_3/analysis/evaluation_runs.csv')) if r['stage']=='evaluation']; print('v73 episodes',len(Q))
D={(r['case_id'][-5:],r['label']):r for r in Q}
def cell(r): return r['checks'] if r['success']=='True' else f"실패 {r['best_removed']}/{r['required_removed']}"
for lab in ('first_A','first_B','first_C','first_B_S5','first_C_S5','second_A_none_r1','second_B_base_r1','second_C_base_r1','second_B_S5note_r1','second_C_S5note_r1','second_B_note_r1','second_B_note_r2','second_C_note_r1','second_C_note_r2'):
    print(lab,[cell(D[(c,lab)]) for c in ('02260','02991','05879','03937')])
for lab in ('first_A','first_B','first_C','first_B_S5','first_C_S5'):
    has(f"{st.mean(int(D[(c,lab)]['total_tokens']) for c in ('02260','02991','05879','03937')):,.0f}",'tok '+lab)
n2=[r for r in Q if 'note' in r['label']]; print('v73 note',len(n2),sum(r['success']=='True' for r in n2),sum(int(r['checks'])==int(r['required_removed']) for r in n2))
n0=[r for r in Q if r['label'].startswith('second') and 'note' not in r['label']]; print('v73 no note',len(n0),sum(r['success']=='True' for r in n0))
for s in ('2,081','1,312','1,054','910','754','548','33,592,320','280,728','23,723','148.5','2,162','134,142','3,860','33,528','17,898','0.73 mm','0.50 mm','13,324','6,063','3,611','1,051','44회','117회','38회','14,643','16,074','37,910','44,314','1,906','6,368'): has(s)
import math; assert math.factorial(6)*6**6==33592320
print('ok',ok,'missing',bad)
