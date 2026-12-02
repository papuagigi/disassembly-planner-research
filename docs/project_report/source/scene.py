"""Render helpers for the report. Reads stored cases/records only; writes to the scratchpad."""
import sys, json, copy, math, numpy as np, mujoco
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '.')
from disassembly_real_v3.simulator import FullDisassemblySim
FONT = '/System/Library/Fonts/AppleSDGothicNeo.ttc'
def font(sz, bold=False): return ImageFont.truetype(FONT, sz, index=6 if bold else 2)
PAL = ['#5b8fd6','#e08a4f','#46b08a','#d9a728','#c97ba3','#8a7bd1','#69a84f','#d06a5f','#5aa7b8','#b58b5a','#8f9aa8','#c2b04a']
GREY = '#aab2bd'
RED, AMB, GRN = '#d03b3b', '#e0930a', '#0a8a3a'
def rgb(h): return tuple(int(h[i:i+2],16) for i in (1,3,5))
def rgba(h): return [c/255 for c in rgb(h)]+[1]
class Scene:
    def __init__(self, case, W=640, H=480, ss=2, az=135, el=-28, zoom=1.75, look=None):
        self.sim = FullDisassemblySim(case, max_checks=240); self.W, self.H, self.ss = W, H, ss
        self.az, self.el, self.zoom = az, el, zoom
        self.parts = list(self.sim.parts); free=[p for p in self.parts if not self.sim.parts[p].get('fixed')]
        self.fixed=[p for p in self.parts if self.sim.parts[p].get('fixed')]
        self.color={p:PAL[i%len(PAL)] for i,p in enumerate(free)}; self.color.update({p:GREY for p in self.fixed})
        self.frame(self.sim.poses)
    def frame(self, poses, extra=1.0):
        lo=np.min([self.sim.bounds(p,poses)[0] for p in poses],axis=0); hi=np.max([self.sim.bounds(p,poses)[1] for p in poses],axis=0)
        self.look=(lo+hi)/2; self.dist=self.zoom*float(np.linalg.norm(hi-lo))*extra; self.lo,self.hi=lo,hi
    def cam(self):
        c=mujoco.MjvCamera(); c.lookat[:]=self.look; c.distance=self.dist; c.azimuth=self.az; c.elevation=self.el; return c
    def project(self, p, fovy=45):
        a,e=math.radians(self.az),math.radians(self.el); f=np.array([math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)])
        pos=self.look-self.dist*f; r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); d=np.asarray(p)-pos; dep=float(d@f)
        k=(self.H/2)/math.tan(math.radians(fovy)/2); return self.W/2+k*float(d@r)/dep, self.H/2-k*float(d@u)/dep
    def build(self, remaining, poses):
        self.sim.remaining=list(remaining); m,d,ids,g=self.sim._build(list(remaining),copy.deepcopy(poses))
        self.style(m, ids); return m,d,ids
    def style(self, m, ids, override=None):
        m.vis.headlight.ambient[:]=.42; m.vis.headlight.diffuse[:]=.5; m.vis.headlight.specular[:]=.05
        m.vis.global_.offwidth=self.W*self.ss; m.vis.global_.offheight=self.H*self.ss
        b2p={b:p for p,b in ids.items()}
        for i in range(m.ngeom):
            if m.geom_group[i]==2 and m.geom_bodyid[i] in b2p:
                p=b2p[m.geom_bodyid[i]]; m.geom_rgba[i]=rgba((override or {}).get(p,self.color[p]))
            elif m.geom_group[i]==0: m.geom_rgba[i]=[.94,.95,.965,1]
    def shot(self, m, d, ids, groups=(0,2), override=None, floor=True, shadow=True):
        self.style(m, ids, override)
        R=mujoco.Renderer(m,self.H*self.ss,self.W*self.ss); opt=mujoco.MjvOption(); opt.geomgroup[:]=0
        for k in groups: opt.geomgroup[k]=1
        if not floor: opt.geomgroup[0]=0
        cam=self.cam(); R.update_scene(d,camera=cam,scene_option=opt); R.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW]=1; im=R.render().astype(float)
        R.update_scene(d,camera=cam,scene_option=opt); R.scene.flags[mujoco.mjtRndFlag.mjRND_SHADOW]=0; ns=R.render().astype(float)
        R.enable_segmentation_rendering(); R.update_scene(d,camera=cam,scene_option=opt); seg=R.render()[:,:,0]; R.close()
        bg=np.array([246,248,251.]); fl=np.isin(seg,[i for i in range(m.ngeom) if m.geom_group[i]==0])
        ratio=np.clip(im.mean(2)/np.maximum(ns.mean(2),1),.0,1)[...,None]; ratio=.55+.45*ratio if shadow else np.ones_like(ratio)
        out=.35*im+.65*ns; out[fl]=(bg*ratio)[fl]; out[seg<0]=bg
        return Image.fromarray(np.clip(out,0,255).astype(np.uint8)).resize((self.W,self.H),Image.LANCZOS)
def checkpoints(result):
    """state (poses) keyed by the remaining-part set, from stored checkpoints."""
    out={}
    for v in result['recovery_state']['checkpoints'].values(): out[tuple(sorted(v['state']['remaining']))]=v['state']
    return out
def label(im, sc, pts, sz=15):
    dr=ImageDraw.Draw(im); f=font(sz,True)
    for t,p in pts:
        x,y=sc.project(p); w=dr.textlength(t,font=f); r=max(w/2+6,sz*.72)
        dr.rounded_rectangle([x-r,y-sz*.72,x+r,y+sz*.72],radius=sz*.7,fill=(255,255,255),outline=(60,70,85)); dr.text((x-w/2,y-sz*.6),t,font=f,fill=(20,28,40))
    return im
def tags(im, sc, items, sz=14, dy=34):
    """items: (text, 3D point[, dy]) -> pill above the part with a leader line."""
    dr=ImageDraw.Draw(im); f=font(sz,True)
    for it in items:
        t,p=it[0],it[1]; h=it[2] if len(it)>2 else dy; x,y=sc.project(p); w=dr.textlength(t,font=f); r=w/2+7; yy=y-h
        dr.line([x,y,x,yy],fill=(90,100,115),width=1); dr.ellipse([x-2.5,y-2.5,x+2.5,y+2.5],fill=(60,70,85))
        dr.rounded_rectangle([x-r,yy-sz*.75,x+r,yy+sz*.75],radius=sz*.7,fill=(255,255,255),outline=(120,130,145)); dr.text((x-w/2,yy-sz*.62),t,font=f,fill=(20,28,40))
    return im
def arrow(im, sc, p, v, length=.06, color=RED, width=5):
    dr=ImageDraw.Draw(im); a=np.array(sc.project(p)); b=np.array(sc.project(np.asarray(p)+np.asarray(v)*length)); u=b-a; n=np.linalg.norm(u)
    if n<1: return im
    u/=n; q=np.array([-u[1],u[0]]); dr.line([tuple(a),tuple(b-u*9)],fill=rgb(color),width=width)
    dr.polygon([tuple(b),tuple(b-u*15+q*8),tuple(b-u*15-q*8)],fill=rgb(color)); return im
def banner(im, title, sub, col, h=56):
    W,H=im.size; o=Image.new('RGB',(W,H+h),(255,255,255)); o.paste(im,(0,h)); dr=ImageDraw.Draw(o)
    dr.rectangle([0,0,6,h],fill=rgb(col)); dr.text((16,6),title,font=font(17,True),fill=rgb(col)); dr.text((16,31),sub,font=font(14),fill=(70,78,92)); return o
def move(m,d,ids,pid,base,delta):
    j=m.body_jntadr[ids[pid]]; q=m.jnt_qposadr[j]; d.qpos[q:q+3]=base+delta; mujoco.mj_forward(m,d)
def basepos(m,d,ids,pid):
    j=m.body_jntadr[ids[pid]]; q=m.jnt_qposadr[j]; return d.qpos[q:q+3].copy()
def save_gif(frames, path, ms=120, colors=192, hold=0):
    idx=sorted({0,len(frames)//6,len(frames)//3,len(frames)//2,2*len(frames)//3,5*len(frames)//6,len(frames)-1}); w,h=frames[0].size
    mos=Image.new('RGB',(w,h*len(idx)))
    for i,k in enumerate(idx): mos.paste(frames[k].convert('RGB'),(0,i*h))
    pal=mos.quantize(colors=255,method=Image.Quantize.MEDIANCUT,kmeans=3,dither=Image.Dither.NONE)
    fr=[f.convert('RGB').quantize(palette=pal,dither=Image.Dither.NONE) for f in frames]
    dur=ms if isinstance(ms,list) else [ms]*len(fr)
    if hold: dur[-1]+=hold
    fr[0].save(path,save_all=True,append_images=fr[1:],duration=dur,loop=0,optimize=True)
def load(p): return json.load(open(p))
