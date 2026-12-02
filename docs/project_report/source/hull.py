import sys; sys.path.insert(0,sys.argv[1])
from scene import *
import trimesh, glob, os
from scipy.spatial import ConvexHull
from pathlib import Path
out=sys.argv[1]+'/img/'; tmp=Path(sys.argv[1])/'hulltmp'; tmp.mkdir(exist_ok=True)
base=Path('disassembly_repair_v7_4/data/assemblies/pilot/asap_08183/prepared').resolve()
src=trimesh.load(base/'visual_2.obj',force='mesh',process=True); V=np.asarray(src.vertices)
print('ext',np.ptp(src.bounds,axis=0)*1000,'faces',len(src.faces),'wt',src.is_watertight)
h=ConvexHull(V); F=np.array(h.simplices); c=V.mean(0); n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); flip=((V[F].mean(1)-c)*n).sum(1)<0; F[flip]=F[flip][:,::-1]; hm=trimesh.Trimesh(V,F,process=False)
import io
open(tmp/'hull.obj','w').write(chr(10).join([f'v {x} {y} {z}' for x,y,z in V]+[f'f {x+1} {y+1} {z+1}' for x,y,z in F])+chr(10))
files=sorted(glob.glob(str(base/'collision_2_*.obj'))); print(len(files),'vol ratio hull',h.volume/src.volume,'aabb',np.prod(np.ptp(src.bounds,axis=0))/src.volume)
rng=np.random.default_rng(3)
def rend(kind):
    assets,geoms='',''
    if kind=='src': assets=f'<mesh name="a" file="{base}/visual_2.obj"/>'; geoms='<geom type="mesh" mesh="a" rgba=".28 .69 .54 1"/>'
    if kind=='box':
        e=np.ptp(src.bounds,axis=0)/2; geoms=f'<geom type="box" size="{e[0]} {e[1]} {e[2]}" rgba=".82 .45 .40 1"/>'
    if kind=='hull': assets=f'<mesh name="a" file="{tmp}/hull.obj"/>'; geoms='<geom type="mesh" mesh="a" rgba=".88 .60 .25 1"/>'
    if kind=='coacd':
        for i,f in enumerate(files):
            c=rng.uniform(.3,.95,3); assets+=f'<mesh name="h{i}" file="{f}"/>'; geoms+=f'<geom type="mesh" mesh="h{i}" rgba="{c[0]:.2f} {c[1]:.2f} {c[2]:.2f} 1"/>'
    x=f'<mujoco><compiler meshdir="/" balanceinertia="true" inertiafromgeom="true"/><asset>{assets}</asset><worldbody><body>{geoms}<freejoint/></body></worldbody></mujoco>'
    m=mujoco.MjModel.from_xml_string(x); m.vis.headlight.ambient[:]=.45; m.vis.headlight.diffuse[:]=.55; m.vis.headlight.specular[:]=0.05
    W,H,ss=360,300,2; m.vis.global_.offwidth=W*ss; m.vis.global_.offheight=H*ss; d=mujoco.MjData(m); mujoco.mj_forward(m,d)
    cam=mujoco.MjvCamera(); cam.distance=.075; cam.azimuth=28; cam.elevation=-14; cam.lookat[:]=[0,0,0]
    R=mujoco.Renderer(m,H*ss,W*ss); R.update_scene(d,camera=cam); R.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW]=0; im=R.render().copy(); R.enable_segmentation_rendering(); R.update_scene(d,camera=cam); s=R.render()[:,:,0]; R.close()
    im[s<0]=(246,248,251); return Image.fromarray(im).resize((W,H),Image.LANCZOS)
for k in ('src','box','hull','coacd'): rend(k).save(out+f'hull_{k}.png')
# cross section through the hub, plane x = mid of hub
def segs(mesh,x0):
    T=np.asarray(mesh.vertices)[np.asarray(mesh.faces)]; S=[]
    for t in T:
        s=t[:,0]-x0
        if (s>0).all() or (s<0).all(): continue
        P=[]
        for i in range(3):
            a,b=t[i],t[(i+1)%3]; sa,sb=s[i],s[(i+1)%3]
            if (sa>0)!=(sb>0): P.append(a+(b-a)*(sa/(sa-sb)))
        if len(P)==2: S.append((P[0][1:],P[1][1:]))
    return S
def fill(S,grid_y,grid_z):
    out=np.zeros((len(grid_z),len(grid_y)),bool)
    for j,z in enumerate(grid_z):
        xs=[]
        for a,b in S:
            if (a[1]>z)!=(b[1]>z): xs.append(a[0]+(b[0]-a[0])*(z-a[1])/(b[1]-a[1]))
        xs=np.sort(xs); 
        out[j]=(np.searchsorted(xs,grid_y)%2)==1
    return out
ax=trimesh.load(base/'visual_0.obj',force='mesh',process=True); aext=np.ptp(ax.bounds,axis=0); print('axle ext mm',aext*1000)
N=420; lim=float(np.max(np.abs(V[:,1:])))*1.06; gy=np.linspace(-lim,lim,N); gz=np.linspace(lim,-lim,N)
hulls=[trimesh.load(f,force='mesh',process=True) for f in files]
for x0 in (0.004,):
    A=fill(segs(src,x0),gy,gz); B=fill(segs(hm,x0),gy,gz); C=np.zeros_like(A)
    for hh in hulls:
        s=segs(hh,x0)
        if s: C|=fill(s,gy,gz)
    yy,zz=np.meshgrid(gy,gz)
    box=(np.abs(yy)<=np.ptp(V[:,1])/2)&(np.abs(zz)<=np.ptp(V[:,2])/2)
    print('section area mm2',[float(q.sum()*(gy[1]-gy[0])**2*1e6) for q in (A,box,B,C)],'extra vs src %',[float(((q&~A).sum())/A.sum()) for q in (box,B,C)],'missing %',[float(((A&~q).sum())/A.sum()) for q in (box,B,C)])
    # axle position relative to wheel: shared frame poses
    sim=FullDisassemblySim('disassembly_repair_v7_4/cases/pilot/asap_08183.json',max_checks=240); pw,pa=sim.poses['2'],sim.poses['0']
    from scipy.spatial.transform import Rotation as Ro
    q=lambda p: Ro.from_quat([p['quaternion'][1],p['quaternion'][2],p['quaternion'][3],p['quaternion'][0]])
    Va=q(pa).apply(np.asarray(ax.vertices))+np.array(pa['position']); Vl=q(pw).inv().apply(Va-np.array(pw['position'])); am=trimesh.Trimesh(Vl,ax.faces,process=False); D=fill(segs(am,x0),gy,gz); print('axle section px',D.sum())
    for name,M in (('src',A),('box',box),('hull',B),('coacd',C)):
        im=np.full((N,N,3),255,np.uint8); im[M]=(206,214,224); ov=M&D; im[D]=(91,143,214); im[ov]=(208,59,59)
        if name!='src': im[M&~A&~D]=(240,178,120)
        Image.fromarray(im).resize((300,300),Image.LANCZOS).save(out+f'sec_{name}.png'); print(name,'axle overlap %',float(ov.sum()/max(1,D.sum())))
