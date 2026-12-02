import sys; sys.path.insert(0,sys.argv[1])
from scene import *
out=sys.argv[1]+'/img/'; info={}
for ver,ids_ in [('disassembly_repair_v7_4',['asap_04098','asap_07711','asap_07714','asap_08203','asap_03391','asap_04714','asap_06262','asap_06414','asap_00650','asap_01680','asap_02874','asap_08183']),('disassembly_repair_v7_3',['asap_02260','asap_02991','asap_05879','asap_03937'])]:
    for c in ids_:
        sc=Scene(f'{ver}/cases/pilot/{c}.json',W=300,H=230,zoom=1.22,az=128,el=-26); m,d,ids=sc.build(sc.parts,sc.sim.poses); sc.shot(m,d,ids).save(out+f'g_{c}.png')
        poses=copy.deepcopy(sc.sim.poses); ctr=(sc.lo+sc.hi)/2
        info[c]=dict(ver=ver,parts=len(sc.parts),fixed=sc.fixed)
json.dump(info,open(sys.argv[1]+'/gallery.json','w')); print(info)
tiles=[Image.open(out+f'g_{c}.png') for c in info]
o=Image.new('RGB',(300*4,230*4))
for k,t in enumerate(tiles): o.paste(t,((k%4)*300,(k//4)*230))
o.save(out+'gallery_sheet.png')
