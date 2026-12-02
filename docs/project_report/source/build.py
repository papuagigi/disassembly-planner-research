import re, json, base64, io, sys
from pathlib import Path
from PIL import Image
import charts, diag
R=Path(__file__).parent; IMG=R/'img'
d=json.load(open(R/'data.json')); col=json.load(open(R/'collider.json')); gal=json.load(open(R/'gallery.json'))
rows=d['v74']
# jpg for the paper figure
Image.open(IMG/'intent_fig1.png').convert('RGB').crop((0,0,1484,1066)).save(IMG/'intent_fig1.jpg',quality=88)
def uri(n):
    p=IMG/n; mt='gif' if n.endswith('gif') else 'jpeg' if n.endswith('jpg') else 'png'
    return f'data:image/{mt};base64,'+base64.b64encode(p.read_bytes()).decode()
order=['asap_04098','asap_07711','asap_07714','asap_08203','asap_03391','asap_04714','asap_06262','asap_06414','asap_00650','asap_01680','asap_02874','asap_08183']
c74,c73=d['verdict_v7_4'],d['verdict_v7_3']
OK,COLL,UN=charts.OK,charts.COLL,charts.UNST
import statistics as st
def med(k,f): return st.median(float(r[f]) for r in rows if r['condition']==k)
tok=[('1차 A','a1/A/none','A'),('1차 B','a1/B/S5','B'),('1차 C','a1/C/S5','C'),('2차 B','a2/B/S5+note','B'),('2차 C','a2/C/S5+note','C')]
S5=[('frontmatter',205),('Triggers',655),('Procedure',3121),('CODE application',813),('Reference implementation',5264),('GRAPH_DFS application',684),('Evidence',1837),('Limits',745)]
N8=[('frontmatter',191),('Triggers',199),('Procedure',1933),('CODE application',499),('GRAPH_DFS application',477),('Evidence',1811),('Limits',414),('Recorded sequence',539)]
SV={n:getattr(diag,n)() for n in ('planner_loop','relgraph','tree','memory_where','check_flow','sampling','deliver','make_s5','make_note','abc','protocol','trap')}
SV.update(strip=charts.strip(rows),ratio=charts.ratio(col),errhist=charts.errhist(col),timeline=charts.timeline(d['car']),evid=charts.evid(),skillbars=charts.skillbars(S5,N8),
 dumb12=charts.dumb(rows,[('a1/B/S5','a2/B/S5+note','BB','B (SKILL.md + code 생성)','1차 (범용)','2차 (범용 + 조립체별)'),('a1/C/S5','a2/C/S5+note','CC','C (SKILL.md + 순위 + DFS)','1차 (범용)','2차 (범용 + 조립체별)')],order,'CAD별 1차와 2차 낭비 검사 수'),
 dumbAB=charts.dumb(rows,[('a1/A/none','a1/B/S5','AB','SKILL.md의 효과: A → B','A (없음)','B (범용 S5)'),('a1/B/S5','a1/C/S5','BC','구조의 효과: B → C','B (범용 S5)','C (범용 S5)')],order,'CAD별 A와 B, B와 C의 1차 낭비 검사 수'),
 tokens=charts.hbars([(n,med(k,'total_tokens'),charts.COL[a],f'{n}: token 중앙값 {med(k,"total_tokens"):,.0f}') for n,k,a in tok],'',80000,'조건별 token 중앙값'),
 segbar=charts.segbar([('추가 실험',f"물리 검사 {sum(c74[k] for k in ('ok','path_collision','unstable_remainder')):,}회",[('통과',c74['ok'],OK,'#fff'),('경로 충돌',c74['path_collision'],COLL,'#fff'),('불안정',c74['unstable_remainder'],UN,'#3a2a00')]),('제출 실험',f"물리 검사 {sum(c73[k] for k in ('ok','path_collision','unstable_remainder')):,}회",[('통과',c73['ok'],OK,'#fff'),('경로 충돌',c73['path_collision'],COLL,'#fff'),('불안정',c73['unstable_remainder'],UN,'#3a2a00')])],'물리 검사 판정 구성'))
body=''.join((R/f'body{i}.html').read_text() for i in (1,2,3))
g=''
for c in order+['asap_02991','asap_05879','asap_03937','asap_02260']:
    i=gal[c]; g+=f'<figure><img src="{uri(f"g_{c}.png")}" alt="{c} 조립체"><figcaption><b>{c}</b><br>{i["parts"]}부품 · {"추가" if i["ver"].endswith("7_4") else "제출"} 실험</figcaption></figure>'
body=body.replace('%%gallery%%',g)
body=re.sub(r'%%svg:(\w+)%%',lambda m:SV[m.group(1)],body); body=re.sub(r'%%img:([\w.]+)%%',lambda m:uri(m.group(1)),body)
ids=re.findall(r'<figure id="(\w+)"',body); num={k:i+1 for i,k in enumerate(ids)}
body=body.replace('%%NFIG%%',str(len(ids)))
n=[0]
def cap(m): n[0]+=1; return f'그림 {n[0]}.'
body=re.sub(r'그림 ##\.',cap,body); assert n[0]==len(ids),(n,len(ids))
text_refs=set(re.findall(r'@([a-z][a-z0-9]*)',re.sub(r'data:[^"]*|<svg.*?</svg>','',body,flags=re.S))); assert text_refs<=set(num)|set(),text_refs-set(num)
FINAL={0:1,1:1,2:0,3:1,4:0,5:0,6:1,7:1,8:1,9:0}
PAIR={'은':('은','는'),'는':('은','는'),'을':('을','를'),'를':('을','를'),'이':('이','가'),'가':('이','가'),'과':('과','와'),'와':('과','와')}
def ref(m):
    k,p=m.group(1),m.group(2) or ''
    if k not in num: return m.group(0)
    if p in PAIR: p=PAIR[p][0 if FINAL[num[k]%10] else 1]
    return f'<a href="#{k}">그림 {num[k]}</a>{p}'
parts=re.split(r'(<svg.*?</svg>|data:image[^"]*)',body,flags=re.S); body=''.join(q if i%2 else re.sub(r'@([a-z][a-z0-9]*)([은는을를과와](?=[\s,.]))?',ref,q) for i,q in enumerate(parts))

NB=re.compile(r'(SKILL\.md|§\d+|\d{1,3}(?:,\d{3})+(?:\.\d+)?|[−-]?\d+\.\d+)')
UNIT=re.compile(r'(\d) (mm|m/s|ms|bytes|token|GiB|step|kg/m³)')
def nb_text(seg): return NB.sub(r'<span class="nb">\1</span>',UNIT.sub('\\1\u00a0\\2',seg))
out=[]; skip=0
for tok in re.split(r'(<[^>]+>)',body):
    if tok.startswith('<'):
        m=re.match(r'<(/?)(svg|pre|code)\b',tok)
        if m and not tok.endswith('/>'): skip+= -1 if m.group(1) else 1
        out.append(tok)
    else: out.append(tok if skip else nb_text(tok))
body=''.join(out)
js='''(()=>{const t=document.getElementById('tip');const show=(e,el)=>{t.textContent=el.dataset.tip;t.style.display='block';const r=el.getBoundingClientRect();let x=(e.clientX||r.left+r.width/2)+14,y=(e.clientY||r.top)+14;const w=t.offsetWidth,h=t.offsetHeight;if(x+w>innerWidth-8)x=innerWidth-w-8;if(y+h>innerHeight-8)y=y-h-28;t.style.left=x+'px';t.style.top=y+'px'};document.querySelectorAll('.m').forEach(el=>{el.addEventListener('pointermove',e=>show(e,el));el.addEventListener('pointerleave',()=>t.style.display='none');el.addEventListener('focus',()=>show({},el));el.addEventListener('blur',()=>t.style.display='none')})})();'''
html=f'<!doctype html>\n<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>LLM 기반 Disassembly Planner 프로젝트 이해 보고서</title><style>{(R/"style.css").read_text()}</style></head><body><main>{body}</main><div id="tip" role="status"></div><script>{js}</script></body></html>'
out=Path(sys.argv[1]); out.write_text(html); print(out,len(html)/1e6,'MB figures',len(ids),num)
