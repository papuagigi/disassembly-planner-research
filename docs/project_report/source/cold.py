import json,glob,trimesh,numpy as np,statistics as st,sys
from pathlib import Path
from scipy.spatial import ConvexHull
rows=[]
for ver in ['disassembly_repair_v7_3','disassembly_repair_v7_4']:
    for c in sorted(glob.glob(f'{ver}/cases/pilot/*.json')):
        d=json.load(open(c)); pdir=Path(ver)/'data/assemblies/pilot'/d['id']/'prepared'
        for p in d['parts']:
            m=json.load(open(pdir/f"part_{p['id']}_preparation.json"))['collision_preparation']
            mesh=trimesh.load(pdir/f"visual_{p['id']}.obj",force='mesh',process=False)
            v=m['source_volume_m3']; ext=np.ptp(mesh.bounds,axis=0); hv=ConvexHull(np.asarray(mesh.vertices)).volume
            q=m['source_quality_samples']
            rows.append(dict(ver=ver[-4:],cid=d['id'],pid=p['id'],method=m['method'],aabb=float(np.prod(ext))/v,hull=hv/v,coacd=m['sum_hull_volume_m3']/v,hulls=m['hull_count'],faces=len(mesh.faces),err=q['maximum_mismatch_surface_distance_m']*1000,n=q['sample_count']))
json.dump(rows,open(sys.argv[1]+'/collider.json','w'))
R=[r for r in rows if r['ver']=='v7_4']; N=[r for r in R if r['method']=='coacd']
print(len(R),len(N),sum(r['hulls'] for r in R),st.median(r['hulls'] for r in R),max(r['hulls'] for r in R),sum(r['faces'] for r in R))
for k in ('aabb','hull','coacd'): print(k,st.median(r[k] for r in N),max(r[k] for r in N),min(r[k] for r in N))
print('err max',max(r['err'] for r in R),'n',sum(r['n'] for r in R),'zero err parts',sum(r['err']==0 for r in R),'>0.5',sum(r['err']>.5 for r in R))
R3=[r for r in rows if r['ver']=='v7_3']; print('v73',len(R3),sum(r['hulls'] for r in R3),max(r['err'] for r in R3),sum(r['n'] for r in R3),sum(r['method']=='coacd' for r in R3),sum(r['faces'] for r in R3))
