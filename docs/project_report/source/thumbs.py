import sys; sys.path.insert(0,sys.argv[1])
from scene import *
out=sys.argv[1]+'/img/'
EV='disassembly_repair_v7_4/outputs/evaluation/asap_08183/'; case='disassembly_repair_v7_4/cases/pilot/asap_08183.json'
r=load(EV+'a2_B_note_r1/result.json'); cps=checkpoints(r); T=r['trace']
sc=Scene(case,W=260,H=176,zoom=.92,az=128,el=-26)
for i,t in enumerate(T):
    s=cps[tuple(sorted(t['remaining_before']))]; m,d,ids=sc.build(t['remaining_before'],s['poses']); sc.shot(m,d,ids).save(out+f'st_{i}.png')
last=[p for p in T[-1]['remaining_before'] if p!=T[-1]['part_id']]
fs=r['state']; m,d,ids=sc.build(last,fs['poses']); sc.shot(m,d,ids).save(out+f'st_{len(T)}.png')
# exploded hero
sc2=Scene(case,W=860,H=560,zoom=1.08,az=128,el=-26); poses=copy.deepcopy(sc2.sim.poses)
off={'0':(0,0,.06),'1':(0,0,.06),'2':(-.05,0,0),'3':(-.05,0,0),'4':(.05,0,0),'5':(.05,0,0)}
for p,o in off.items(): poses[p]['position']=(np.array(poses[p]['position'])+o).tolist()
sc2.frame(poses); sc2.dist*=.93
m,d,ids=sc2.build(sc2.parts,poses); im=sc2.shot(m,d,ids); b=lambda p: np.mean(sc2.sim.bounds(p,poses),axis=0)
tags(im,sc2,[('차축 0',b('0'),30),('차축 1',b('1'),30),('바퀴 2',b('2'),56),('바퀴 3',b('3'),48),('바퀴 4',b('4'),52),('바퀴 5',b('5'),62),('차체 6 (고정 부품)',b('6'),46)],16)
im.save(out+'car_exploded.png')
sc3=Scene(case,W=860,H=560,zoom=1.0,az=128,el=-26); m,d,ids=sc3.build(sc3.parts,sc3.sim.poses); im=sc3.shot(m,d,ids)
# direction axes
for name,v in [('+x',sc3.sim.extraction_vector('+x')),('-x',sc3.sim.extraction_vector('-x')),('+y',sc3.sim.extraction_vector('+y')),('-y',sc3.sim.extraction_vector('-y')),('+z',sc3.sim.extraction_vector('+z')),('-z',sc3.sim.extraction_vector('-z'))]:
    c=sc3.look+np.array([0,0,.0]); arrow(im,sc3,c,v,.075,'#33507a',4); x,y=sc3.project(c+v*.09); dr=ImageDraw.Draw(im); f=font(20,True); dr.rounded_rectangle([x-20,y-15,x+20,y+15],radius=8,fill=(255,255,255),outline=(51,80,122)); dr.text((x-dr.textlength(name,font=f)/2,y-12),name,font=f,fill=(20,40,80))
im.save(out+'car_axes.png')
a=Image.open(sys.argv[2]+'/intent_p3.png').convert('RGB'); a.crop((152,250,1636,1420)).save(out+'intent_fig1.png')
