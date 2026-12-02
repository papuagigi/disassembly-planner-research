import sys; sys.path.insert(0,sys.argv[1])
from scene import *
import os
out=sys.argv[1]+'/img/'
# collapse
EV='disassembly_repair_v7_4/outputs/evaluation/asap_07714/'; case='disassembly_repair_v7_4/cases/pilot/asap_07714.json'
r=load(EV+'a1_B_base_r1/result.json'); cps=checkpoints(r)
for t in r['trace']: print(t['checker_call'],t['part_id'],t['direction'],np.round(t['resolved_direction_world'],2).tolist(),t['reason'],t['remaining_before'])
t=r['trace'][10]; s=cps[tuple(sorted(t['remaining_before']))]; pid=t['part_id']; v=np.array(t['resolved_direction_world'])
sc=Scene(case,W=560,H=400,zoom=1.75,az=128,el=-20); sc.look=sc.look+np.array([.06,.06,-.035]); m,d,ids=sc.build(t['remaining_before'],s['poses']); b=basepos(m,d,ids,pid); L=t['extraction_distance_m']; F=[]
c0=np.mean(sc.sim.bounds(pid,s['poses']),axis=0)
for k in range(14):
    a=k/13; move(m,d,ids,pid,b,v*L*a); im=sc.shot(m,d,ids); arrow(im,sc,c0+v*L*a,v,.06,AMB); F.append(banner(im,'부품 0을 빼 본다','경로 충돌 검사는 통과',AMB))
after=[p for p in t['remaining_before'] if p!=pid]; st,_=sc.sim.settle(after,s['poses']); print('stored',t['stability']); print('recomp',st); json.dump(dict(stored=t['stability'],recomputed=st),open(sys.argv[1]+'/recheck_07714.json','w'))
m,d,ids=sc.build(after,s['poses']); ov={p:AMB for p in st['unstable_parts']}
for step in range(750):
    if step%22==0: F.append(banner(sc.shot(m,d,ids,override=ov if step else None),'남은 부품을 1.5초 동안 계산',f'중력·마찰을 적용: {step*2/1000:.2f}초',AMB))
    mujoco.mj_step(m,d)
im=sc.shot(m,d,ids,override=ov); F.append(banner(im,'불안정 → 거절 (빼지 않은 것으로 처리)','최대 이동 210.6 mm (기준 5 mm), 최대 회전 93.1°',AMB))
save_gif(F,out+'collapse.gif',ms=90,hold=2500); F[-1].save(out+'collapse_last.png'); F[0].save(out+'collapse_first.png'); print(len(F),os.path.getsize(out+'collapse.gif')/1e6)
