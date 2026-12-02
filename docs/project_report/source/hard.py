import sys; sys.path.insert(0,sys.argv[1])
from scene import *
import os
out=sys.argv[1]+'/img/'
# hard: 02260 2차 B(S5) 10 checks
EV='disassembly_repair_v7_3/outputs/evaluation/asap_02260/'; print(sorted(os.listdir(EV)))
r=load(EV+'second_B_S5note_r1/result.json'); cps=checkpoints(r); case='disassembly_repair_v7_3/cases/pilot/asap_02260.json'
F=[]; sc=Scene(case,W=560,H=400,zoom=1.15,az=128,el=-34); T=r['trace']; strip=[]
for i,t in enumerate(T):
    s=cps.get(tuple(sorted(t['remaining_before']))); 
    if s is None: print('missing',i); continue
    m,d,ids=sc.build(t['remaining_before'],s['poses']); pid=t['part_id']; v=np.array(t['resolved_direction_world']); L=t['extraction_distance_m']; b=basepos(m,d,ids,pid); c0=np.mean(sc.sim.bounds(pid,s['poses']),axis=0)
    strip.append(sc.shot(m,d,ids))
    for k in range(5):
        a=(k+1)/5*min(1,.16/L); move(m,d,ids,pid,b,v*L*a); im=sc.shot(m,d,ids); arrow(im,sc,c0+v*L*a,v,.05,GRN); F.append(banner(im,f'검사 {i+1}/{len(T)}: 부품 {pid} 제거','11부품 조립체 asap_02260, 2차 시도 B',GRN))
    print(i,pid,t['direction'],t['reason'],round(t['elapsed_seconds'],1))
last=[p for p in T[-1]['remaining_before'] if p!=T[-1]['part_id']]
s=[x for k,x in cps.items() if set(k)==set(last)]
if s:
    m,d,ids=sc.build(last,s[0]['poses']); im=sc.shot(m,d,ids); strip.append(im); F.append(banner(im,'분해 완료: 10개 제거, 낭비 검사 0회','고정 부품 1개만 남음',GRN))
save_gif(F,out+'hard.gif',ms=170,hold=2000); F[2].save(out+'hard_f.png'); print(len(F),os.path.getsize(out+'hard.gif')/1e6, len(strip))
