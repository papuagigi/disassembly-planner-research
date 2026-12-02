import json, statistics as st, html, math, random
from pathlib import Path
COL={'A':'#eb6834','B':'#2a78d6','C':'#1baf7a'}
OK,COLL,UNST='#0ca30c','#d03b3b','#fab219'
INK,SEC,MUT,GRID='#141a24','#4b5563','#7b8494','#e4e8ee'
esc=html.escape
def svg(w,h,body,label,cls='chart'):
    return f'<svg class="{cls}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}" xmlns="http://www.w3.org/2000/svg">{body}</svg>'
def T(x,y,s,size=14,fill=INK,anchor='start',w=400,extra=''):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{w}" {extra}>{esc(str(s))}</text>'
def L(x1,y1,x2,y2,c=GRID,w=1): return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"/>'
def tipc(x,y,r,fill,tip,stroke='#fff',sw=2,hollow=False):
    a=f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{"#fff" if hollow else fill}" stroke="{fill if hollow else stroke}" stroke-width="{2 if hollow else sw}"/>'
    return f'<g class="m" tabindex="0" data-tip="{esc(tip)}"><circle cx="{x:.1f}" cy="{y:.1f}" r="{max(r+5,11)}" fill="transparent"/>{a}</g>'

def strip(rows):
    """wasted checks, one dot per episode, 5 conditions."""
    order=[('a1/A/none','1차 A','SKILL.md 없음','A',True),('a1/B/S5','1차 B','범용','B',True),('a1/C/S5','1차 C','범용','C',True),('a2/B/S5+note','2차 B','범용 + 조립체별','B',False),('a2/C/S5+note','2차 C','범용 + 조립체별','C',False)]
    W,H,x0,x1,top,rowh=1000,430,190,900,46,66; mx=65
    X=lambda v:x0+(x1-x0)*v/mx
    b=''
    for t in range(0,61,10): b+=L(X(t),top-8,X(t),top+rowh*5-6)+T(X(t),top+rowh*5+14,t,13,MUT,'middle')
    b+=T((x0+x1)/2,top+rowh*5+38,'낭비 검사 수 (회) = 물리 검사 수 − 필요한 제거 수',14,SEC,'middle')
    rnd=random.Random(7)
    for i,(k,n,sub,c,hol) in enumerate(order):
        y=top+rowh*i+rowh/2-8; v=sorted(int(r['wasted_checks']) for r in rows if r['condition']==k); med=st.median(v)
        q=st.quantiles(v,n=4,method='inclusive')
        b+=T(x0-18,y-3,n,16,INK,'end',700)+T(x0-18,y+15,sub,12.5,MUT,'end')
        b+=f'<rect x="{X(q[0]):.1f}" y="{y-15}" width="{max(2,X(q[2])-X(q[0])):.1f}" height="30" rx="4" fill="{COL[c]}" opacity=".13"/>'
        b+=f'<line x1="{X(med):.1f}" y1="{y-19}" x2="{X(med):.1f}" y2="{y+19}" stroke="{INK}" stroke-width="2.5"/>'
        for r in [r for r in rows if r['condition']==k]:
            w=int(r['wasted_checks']); jy=rnd.uniform(-13,13)
            b+=tipc(X(w),y+jy,4.2,COL[c],f"{r['case_id']} {r['rep']}회차: 낭비 검사 {w}회 (검사 {r['checks']}회, 필요한 제거 {r['required_removed']}개)",hollow=hol)
        z=sum(x==0 for x in v)
        if not hol: b+=T(X(8),y+5,f'0회인 에피소드: 36회 중 {z}회',13,SEC,'start',600)
        b+=T(x1+14,y+5,f'중앙값 {med:g}회',14,INK,'start',700)
    return svg(W,H,b,'조건별 낭비 검사 수 분포. 1차 A 중앙값 10회, 1차 B 6회, 1차 C 8회, 2차 B 0회, 2차 C 0회')

def dumb(rows,pairs,order=None,title='',xmax=48):
    """per-CAD dumbbell small multiples; pairs=[(cond_x,cond_y,arm,label)]"""
    cads=order; n=len(cads); W=1000; top=52; rh=26; H=top+rh*n+54; gap=40; lw=146; pw=(W-lw-gap-26)/len(pairs)
    mean=lambda c,k: st.mean(int(r['wasted_checks']) for r in rows if r['case_id']==c and r['condition']==k)
    b=''
    for i,c in enumerate(cads):
        y=top+rh*i+rh/2; p=next(r['tier'] for r in rows if r['case_id']==c)
        b+=T(lw-10,y+5,c,13.5,INK,'end')+T(2,y+5,f'{p}부품' if i==0 or next(r['tier'] for r in rows if r['case_id']==cads[i-1])!=p else '',12.5,MUT)
    for j,(kx,ky,arm,lab,hx,hy) in enumerate(pairs):
        ox=lw+j*(pw+gap); X=lambda v:ox+pw*v/xmax
        b+=T(ox,20,lab,15,INK,'start',700)
        for t in range(0,xmax+1,10): b+=L(X(t),top-6,X(t),top+rh*n)+T(X(t),top+rh*n+18,t,12.5,MUT,'middle')
        for i,c in enumerate(cads):
            y=top+rh*i+rh/2; a,e=mean(c,kx),mean(c,ky); d=e-a
            b+=f'<line x1="{X(a):.1f}" y1="{y}" x2="{X(e):.1f}" y2="{y}" stroke="{"#9aa4b2"}" stroke-width="2"/>'
            b+=tipc(X(a),y,5,COL[arm[0]],f'{c}: {hx} {a:.1f}회 → {hy} {e:.1f}회 (3회 평균)',hollow=True)
            b+=tipc(X(e),y,5.5,COL[arm[1]],f'{c}: {hx} {a:.1f}회 → {hy} {e:.1f}회 (3회 평균)')
        b+=T(ox+pw/2,top+rh*n+40,'낭비 검사 수 (회, CAD별 3회 평균)',13,SEC,'middle')
        # legend
        lx=ox; ly=38
        b+=f'<circle cx="{lx+6}" cy="{ly-4}" r="5" fill="#fff" stroke="{COL[arm[0]]}" stroke-width="2"/>'+T(lx+17,ly,hx,12.5,SEC)
        b+=f'<circle cx="{lx+17+12.5*len(hx)*.62+26}" cy="{ly-4}" r="5.5" fill="{COL[arm[1]]}"/>'+T(lx+17+12.5*len(hx)*.62+38,ly,hy,12.5,SEC)
    return svg(W,H,b,title)

def hbars(items,unit,xmax,title,fmt=lambda v:(f'{v:,.1f}' if v%1 else f'{v:,.0f}'),W=1000,lw=200,rh=40):
    H=20+rh*len(items)+36; x0=lw; x1=W-120; X=lambda v:x0+(x1-x0)*v/xmax; b=''
    step=xmax/4
    for k in range(5): b+=L(X(step*k),10,X(step*k),14+rh*len(items))+T(X(step*k),32+rh*len(items),fmt(step*k),12.5,MUT,'middle')
    for i,(lab,v,c,tip) in enumerate(items):
        y=14+rh*i+rh/2; w=X(v)-x0
        b+=T(x0-12,y+5,lab,14.5,INK,'end',600)
        if v>0: b+=f'<g class="m" tabindex="0" data-tip="{esc(tip)}"><path d="M{x0} {y-10}H{x0+max(0,w-4):.1f}Q{x0+w:.1f} {y-10} {x0+w:.1f} {y-6}V{y+6}Q{x0+w:.1f} {y+10} {x0+max(0,w-4):.1f} {y+10}H{x0}Z" fill="{c}"/></g>'
        b+=T(X(v)+10,y+5,fmt(v)+unit,14.5,INK,'start',700)
    b+=L(x0,10,x0,14+rh*len(items),'#c3cad4')
    return svg(W,H,b,title)

def segbar(rows,title):
    """verdict composition: thin labelled segments."""
    W=1000; rh=74; H=rh*len(rows)+34; b=''; x0,x1=190,980
    for i,(lab,sub,parts) in enumerate(rows):
        y=12+rh*i; tot=sum(v for _,v,_,_ in parts); x=x0
        b+=T(x0-16,y+20,lab,15,INK,'end',700)+T(x0-16,y+39,sub,12.5,MUT,'end')
        for name,v,c,ink in parts:
            w=(x1-x0)*v/tot
            b+=f'<g class="m" tabindex="0" data-tip="{esc(f"{lab}: {name} {v:,}회 ({v/tot*100:.1f}%)")}"><rect x="{x:.1f}" y="{y+6}" width="{max(1,w-2):.1f}" height="28" rx="4" fill="{c}"/></g>'
            s=f'{v:,}회 ({v/tot*100:.0f}%)'
            if w>110: b+=T(x+10,y+25,s,13.5,ink,'start',700)
            elif w>44: b+=T(x+8,y+25,f'{v/tot*100:.0f}%',13,ink,'start',700)
            else: b+=T(x1,y+52,f'{name} {s}',12.5,SEC,'end')
            x+=w
    lx=x0; ly=H-8
    for name,c,ic in (('통과 ✓',OK,''),('경로 충돌 ×',COLL,''),('불안정 !',UNST,'')):
        b+=f'<rect x="{lx}" y="{ly-11}" width="13" height="13" rx="3" fill="{c}"/>'+T(lx+19,ly,name,13,SEC); lx+=120
    return svg(W,H,b,title)

def ratio(rows):
    N=[r for r in rows if r['ver']=='v7_4' and r['method']=='coacd']
    W,H=1000,250; x0,x1,top,rh=210,860,22,62; lo,hi=math.log10(.9),math.log10(50); X=lambda v:x0+(x1-x0)*(math.log10(v)-lo)/(hi-lo); b=''
    for t in (1,2,5,10,20,50): b+=L(X(t),top-8,X(t),top+rh*3)+T(X(t),top+rh*3+18,f'{t}배',13,MUT,'middle')
    b+=T((x0+x1)/2,top+rh*3+40,'충돌 형상의 부피 ÷ 원본 부품의 부피 (log 축, 1배 = 원본과 같음)',13.5,SEC,'middle')
    rnd=random.Random(3)
    for i,(k,n,sub,c) in enumerate((('aabb','상자 1개','비교용','#b0b7c3'),('hull','convex hull 1개','비교용','#8b95a5'),('coacd','CoACD hull 묶음','이 연구가 쓰는 것','#2a78d6'))):
        y=top+rh*i+rh/2-6; v=[r[k] for r in N]
        b+=T(x0-16,y-2,n,15,INK,'end',700)+T(x0-16,y+16,sub,12.5,MUT,'end')
        for r in N: b+=tipc(X(max(r[k],.92)),y+rnd.uniform(-13,13),4.5,c,f"{r['cid']} 부품 {r['pid']}: 원본 부피의 {r[k]:.3f}배 (hull {r['hulls']:,}개)")
        m=st.median(v); b+=f'<line x1="{X(m):.1f}" y1="{y-19}" x2="{X(m):.1f}" y2="{y+19}" stroke="{INK}" stroke-width="2.5"/>'+T(x1+14,y-3,f'중앙값 {m:.2f}배',13.5,INK,'start',700)+T(x1+14,y+15,f'최대 {max(v):.1f}배' if max(v)>1.1 else f'최대 {max(v):.3f}배',12.5,MUT)
    return svg(W,H,b,'볼록하지 않은 부품 50개의 충돌 형상 부피 비율')

def errhist(rows):
    R=sorted([r for r in rows if r['ver']=='v7_4'],key=lambda r:r['err']); W,H=1000,260; x0,x1,top,base=80,960,30,200; Y=lambda v:base-(base-top)*v/1.1; n=len(R); X=lambda i:x0+14+(x1-x0-28)*i/(n-1); b=''
    for t in (0,.2,.4,.6,.8,1.0): b+=L(x0,Y(t),x1,Y(t))+T(x0-10,Y(t)+4,f'{t:.1f}',12.5,MUT,'end')
    b+=f'<line x1="{x0}" y1="{Y(1)}" x2="{x1}" y2="{Y(1)}" stroke="{COLL}" stroke-width="2"/>'+T(x0+8,Y(1)-7,'통과 기준 1 mm',13.5,INK,'start',700)
    for i,r in enumerate(R): b+=tipc(X(i),Y(r['err']),4.6,'#2a78d6',f"{r['cid']} 부품 {r['pid']}: 최대 {r['err']:.3f} mm (표본점 {r['n']:,}개)")
    m=R[-1]; b+=T(X(n-1)-10,Y(m['err'])-9,f"최대 {m['err']:.2f} mm",13.5,INK,'end',700)
    b+=L(x0,base,x1,base,'#c3cad4')+T((x0+x1)/2,base+26,'부품 72개 (어긋남이 작은 것부터)',13.5,SEC,'middle')+T(x0-10,14,'어긋난 거리 (mm)',13,SEC,'start')
    return svg(W,H-16,b,'부품 72개의 collider 최대 어긋남')

def timeline(car):
    rows=[('a1_A_none_r1','1차 A','SKILL.md 없음'),('a1_B_base_r1','1차 B','범용'),('a1_C_base_r1','1차 C','범용'),('a2_B_note_r1','2차 B','범용 + 조립체별'),('a2_C_note_r1','2차 C','범용 + 조립체별')]
    W=1000; x0=180; cw=21.6; rh=48; H=rh*5+44; b=''
    NAME={'0':'차축 0','1':'차축 1','2':'바퀴 2','3':'바퀴 3','4':'바퀴 4','5':'바퀴 5'}
    for i,(k,n,sub) in enumerate(rows):
        y=8+rh*i; t=car[k]
        b+=T(x0-16,y+17,n,15,INK,'end',700)+T(x0-16,y+34,sub,12.5,MUT,'end')
        for j,e in enumerate(t):
            c,s,kk=(OK,'✓','통과') if e['reason']=='ok' else (COLL,'×','경로 충돌') if e['reason']=='path_collision' else (UNST,'!','불안정')
            x=x0+j*cw
            v=e['v']; d='위' if v[2]>.7 else '아래' if v[2]<-.7 else '옆' if abs(v[0])>.7 else '앞뒤'
            b+=f'<g class="m" tabindex="0" data-tip="{esc(f"{n} 검사 {j+1}: {NAME[e["part"]]} → {d}({e["dir"]}), {kk}")}"><rect x="{x:.1f}" y="{y+6}" width="{cw-2.4:.1f}" height="26" rx="4" fill="{c}"/>'+T(x+(cw-2.4)/2,y+24,s,14,'#fff' if c!=UNST else '#3a2a00','middle',700)+'</g>'
        b+=T(x0+len(t)*cw+8,y+24,f'{len(t)}회',14,INK,'start',700)
    lx=x0; ly=H-10
    for name,c in (('통과 ✓',OK),('경로 충돌 ×',COLL),('불안정 !',UNST)):
        b+=f'<rect x="{lx}" y="{ly-11}" width="13" height="13" rx="3" fill="{c}"/>'+T(lx+19,ly,name,13,SEC); lx+=120
    return svg(W,H,b,'asap_08183의 조건별 물리 검사 기록')

def evid():
    items=[('위 방향',29.5,888),('옆 방향',14.7,2177),('아래 방향',0.0,546)]
    return hbars([(n,v,'#2a78d6',f'{n}: 통과율 {v}% (시도 {k:,}회)') for n,v,k in items],'%',40,'개발 기록의 방향별 통과율',fmt=lambda v:f'{v:g}' ,W=1000,lw=170,rh=36)

def skillbars(a,b_):
    """section share of S5 and one assembly SKILL.md."""
    W=1000; b=''; y=14; x0,x1=0,1000
    colors={'frontmatter':'#c9d2de','Triggers':'#7aa7e0','Procedure':'#2a78d6','CODE application':'#f0a878','Reference implementation':'#eb6834','GRAPH_DFS application':'#1baf7a','Evidence':'#8f7fe0','Limits':'#9aa4b2','Recorded sequence':'#d9a400'}
    for title,secs in ((f'범용 SKILL.md S5 (13,324 bytes)',a),(f'조립체별 SKILL.md asap_08183 (6,063 bytes)',b_)):
        tot=sum(v for _,v in secs); b+=T(0,y+6,title,14.5,INK,'start',700); x=0; y+=16
        for n,v in secs:
            w=(x1)*v/tot; b+=f'<g class="m" tabindex="0" data-tip="{esc(f"{n}: {v:,} bytes ({v/tot*100:.0f}%)")}"><rect x="{x:.1f}" y="{y}" width="{max(1.5,w-2):.1f}" height="28" rx="4" fill="{colors[n]}"/></g>'
            t=f'{n} {v/tot*100:.0f}%'
            if w>len(t)*8.2+16: b+=T(x+10,y+19,t,13,'#fff' if n in ('Procedure','Reference implementation') else INK,'start',600)
            x+=w
        y+=62
    H=y+34; lx=0; ly=y-8
    for n,c in colors.items():
        w=26+len(n)*7.6
        if lx+w>990: lx=0; ly+=24
        b+=f'<rect x="{lx}" y="{ly-11}" width="13" height="13" rx="3" fill="{c}"/>'+T(lx+19,ly,n,12.5,SEC); lx+=w+14
    return svg(W,ly+12,b,'SKILL.md 섹션별 분량')
