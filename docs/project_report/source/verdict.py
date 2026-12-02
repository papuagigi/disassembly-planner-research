import sys; sys.path.insert(0,sys.argv[1])
from scene import *
out=sys.argv[1]+'/img/'
EV='disassembly_repair_v7_4/outputs/evaluation/asap_08183/'
case='disassembly_repair_v7_4/cases/pilot/asap_08183.json'
NAME={'0':'차축 0','1':'차축 1','2':'바퀴 2','3':'바퀴 3','4':'바퀴 4','5':'바퀴 5','6':'차체 6'}
r1=load(EV+'a1_B_base_r1/result.json'); r2=load(EV+'a2_B_note_r1/result.json')
c1,c2=checkpoints(r1),checkpoints(r2)
W,H=380,300
def mk(): return Scene(case,W=W,H=H,zoom=1.12,az=128,el=-26)
# panel 1: accepted (2차 B, check 1): wheel 2 +x
def moving(res,cps,i,n=14):
    sc=mk(); t=res['trace'][i]; s=cps[tuple(sorted(t['remaining_before']))]; pid=t['part_id']; v=np.array(t['resolved_direction_world'])
    L=t.get('collision_distance_m') if t['reason']=='path_collision' else t['extraction_distance_m']
    m,d,ids=sc.build(t['remaining_before'],s['poses']); b=basepos(m,d,ids,pid); return sc,t,s,pid,v,L,m,d,ids,b
N=34; P=[[],[],[]]
sc,t,s,pid,v,L,m,d,ids,b=moving(r2,c2,0); print('ok',t['part_id'],t['direction'],t['reason'],L)
for k in range(N):
    a=min(1,k/18); move(m,d,ids,pid,b,v*L*a); im=sc.shot(m,d,ids); ctr=np.mean(sc.sim.bounds(pid,s['poses']),axis=0)+v*L*a
    if k<18: arrow(im,sc,ctr,v,.05,GRN)
    P[0].append(banner(im,'① 통과 → 제거 확정','바퀴 2를 옆으로 뺌. 걸리지 않고, 남은 부품도 안정',GRN))
sc,t,s,pid,v,L,m,d,ids,b=moving(r1,c1,2); print('coll',t['part_id'],t['direction'],t['reason'],L,t['blockers'],t['collision_details'][:2])
for k in range(N):
    a=min(1,(k%12)/6); move(m,d,ids,pid,b,v*L*a); hit=(k%12)>=6
    im=sc.shot(m,d,ids,override={'0':RED} if hit else None); ctr=np.mean(sc.sim.bounds(pid,s['poses']),axis=0)
    arrow(im,sc,ctr,v,.05,RED)
    P[1].append(banner(im,'② 경로 충돌 → 거절','바퀴 2를 위로 뺌. 차축 0에 걸림',RED))
sc,t,s,pid,v,L,m,d,ids,b=moving(r1,c1,7); print('unst',t['part_id'],t['direction'],t['reason'],t['stability'])
fr=[]
for k in range(12):
    a=k/11; move(m,d,ids,pid,b,v*L*a); im=sc.shot(m,d,ids); arrow(im,sc,np.mean(sc.sim.bounds(pid,s['poses']),axis=0)+v*L*a,v,.05,AMB); fr.append(im)
after=[p for p in t['remaining_before'] if p!=pid]
st,_=sc.sim.settle(after,s['poses']); print('recomputed',st); json.dump(dict(stored=t['stability'],recomputed=st),open(sys.argv[1]+'/recheck_08183.json','w'))
m,d,ids=sc.build(after,s['poses']); every=34
for step in range(750):
    if step%every==0: fr.append(sc.shot(m,d,ids,override={'3':AMB,'4':AMB} if step>0 else None))
    mujoco.mj_step(m,d)
fr.append(sc.shot(m,d,ids,override={'3':AMB,'4':AMB})); fr=(fr+[fr[-1]]*N)[:N]
for im in fr: P[2].append(banner(im,'③ 불안정 → 거절','차축 1을 먼저 뺌. 바퀴 3·4가 22.7 mm 떨어짐',AMB))
F=[]
for k in range(N):
    o=Image.new('RGB',(W*3+24,H+56),(255,255,255))
    for j in range(3): o.paste(P[j][k],(j*(W+12),0))
    F.append(o)
save_gif(F,out+'verdict.gif',ms=110,hold=900); F[N-1].save(out+'verdict_still.png'); F[8].save(out+'verdict_f8.png')
import os; print(os.path.getsize(out+'verdict.gif')/1e6)
