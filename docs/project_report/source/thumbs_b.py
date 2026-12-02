import sys; sys.path.insert(0,sys.argv[1])
from scene import *
out=sys.argv[1]+'/img/'
r=load('disassembly_repair_v7_4/outputs/evaluation/asap_08183/a1_B_base_r1/result.json'); cps=checkpoints(r)
sc=Scene('disassembly_repair_v7_4/cases/pilot/asap_08183.json',W=260,H=176,zoom=.92,az=128,el=-26)
for k,rem in enumerate(['0123456','123456','13456','1456','156','56','6']):
    s=cps.get(tuple(rem)); poses=s['poses'] if s else r['state']['poses']
    m,d,ids=sc.build(list(rem),poses); sc.shot(m,d,ids).save(out+f'sb_{k}.png')
print('ok')
