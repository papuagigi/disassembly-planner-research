import sys; sys.path.insert(0,sys.argv[1])
from scene import *
out=sys.argv[1]+'/img/'
EV='disassembly_repair_v7_4/outputs/evaluation/asap_08183/'; case='disassembly_repair_v7_4/cases/pilot/asap_08183.json'
NAME={'0':'차축 0','1':'차축 1','2':'바퀴 2','3':'바퀴 3','4':'바퀴 4','5':'바퀴 5','6':'차체 6'}
KO={'ok':('통과',GRN),'path_collision':('경로 충돌',RED),'unstable_remainder':('불안정',AMB)}
W,H=560,360
def world(v):
    v=np.array(v); 
    return '위' if v[2]>.7 else '아래' if v[2]<-.7 else ('옆(오른쪽)' if v[0]>.7 else '옆(왼쪽)' if v[0]<-.7 else ('뒤쪽' if v[1]>0 else '앞쪽'))
def cells(im,trace,i,n):
    dr=ImageDraw.Draw(im); W_=im.size[0]; y=im.size[1]-34; w=(W_-32)/24; 
    for k in range(n):
        x=16+k*w; col=KO[trace[k]['reason']][1] if k<=i else '#e3e7ee'
        dr.rounded_rectangle([x,y,x+w-3,y+20],radius=4,fill=rgb(col))
        if k<=i:
            s={'ok':'✓','path_collision':'×','unstable_remainder':'!'}[trace[k]['reason']]; f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Unicode.ttf',13); dr.text((x+(w-3)/2-dr.textlength(s,font=f)/2,y+2),s,font=f,fill=(255,255,255))
    return im
def episode(ep,title):
    r=load(EV+ep+'/result.json'); cps=checkpoints(r); F=[]; waste=0; T=r['trace']
    for i,t in enumerate(T):
        sc=Scene(case,W=W,H=H,zoom=1.0,az=128,el=-26); s=cps[tuple(sorted(t['remaining_before']))]; pid=t['part_id']; v=np.array(t['resolved_direction_world'])
        L=t['collision_distance_m'] if t['reason']=='path_collision' else t['extraction_distance_m']
        m,d,ids=sc.build(t['remaining_before'],s['poses']); b=basepos(m,d,ids,pid); ko,col=KO[t['reason']]; waste+=0 if t['valid'] else 1
        bl={p:RED for p in t['blockers'] if p in sc.parts} if t['reason']=='path_collision' else {}
        c0=np.mean(sc.sim.bounds(pid,s['poses']),axis=0)
        for k in range(4):
            a=(k+1)/4; move(m,d,ids,pid,b,v*L*a); im=sc.shot(m,d,ids,override=bl if k>=2 else None); arrow(im,sc,c0+v*L*a,v,.045,col)
            o=Image.new('RGB',(W,H+100),(255,255,255)); o.paste(im,(0,62)); dr=ImageDraw.Draw(o)
            dr.text((16,6),title,font=font(17,True),fill=(25,32,44)); dr.text((16,33),f'검사 {i+1}/{len(T)}  {NAME[pid]} → {world(v)}',font=font(16),fill=(70,78,92))
            x=16+dr.textlength(f'검사 {i+1}/{len(T)}  {NAME[pid]} → {world(v)}   ',font=font(16)); dr.text((x,33),ko,font=font(16,True),fill=rgb(col))
            t2=f'낭비 검사 {waste}회'; dr.text((W-16-dr.textlength(t2,font=font(16,True)),6),t2,font=font(16,True),fill=(25,32,44)); cells(o,T,i,len(T)); F.append(o)
    print(ep,len(T),waste); return F
A=episode('a1_B_base_r1','1차 시도 B: 범용 SKILL.md만'); B=episode('a2_B_note_r1','2차 시도 B: + 조립체별 SKILL.md')
n=max(len(A),len(B)); fr=[]
for i in range(n):
    o=Image.new('RGB',(W*2+16,H+100),(255,255,255)); o.paste(A[min(i,len(A)-1)],(0,0)); b=B[min(i,len(B)-1)].copy()
    if i>=len(B):
        dr=ImageDraw.Draw(b); t='분해 완료 (6개 제거)'; f=font(20,True); w=dr.textlength(t,font=f); dr.rounded_rectangle([W/2-w/2-14,84,W/2+w/2+14,118],radius=10,fill=rgb(GRN)); dr.text((W/2-w/2,90),t,font=f,fill=(255,255,255))
    if i==n-1:
        a=o; dr=ImageDraw.Draw(a); t='분해 완료 (6개 제거)'; f=font(20,True); w=dr.textlength(t,font=f); dr.rounded_rectangle([W/2-w/2-14,84,W/2+w/2+14,118],radius=10,fill=rgb(GRN)); dr.text((W/2-w/2,90),t,font=f,fill=(255,255,255))
    o.paste(b,(W+16,0)); fr.append(o)
save_gif(fr,out+'compare.gif',ms=190,hold=2500); fr[31].save(out+'compare_f31.png'); fr[-1].save(out+'compare_last.png')
import os; print(os.path.getsize(out+'compare.gif')/1e6)
