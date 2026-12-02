import base64, html
from pathlib import Path
from charts import svg, T, L, esc, INK, SEC, MUT
IMG=Path(__file__).parent/'img'
def uri(n): 
    p=IMG/n; mt='gif' if n.endswith('gif') else 'jpeg' if n.endswith('jpg') else 'png'
    return f'data:image/{mt};base64,'+base64.b64encode(p.read_bytes()).decode()
STY={'llm':('#eaf2fd','#2a78d6'),'host':('#f1f3f6','#7b8494'),'phys':('#fff4e5','#d08700'),'skill':('#e7f7ef','#12915f'),'val':('#ffffff','#9aa4b2'),'good':('#e8f7e8','#0a8a3a'),'bad':('#fdecec','#d03b3b'),'warn':('#fff6df','#d99a00')}
MK='''<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#5b6675"/></marker><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#d03b3b"/></marker><marker id="arg" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#0a8a3a"/></marker></defs>'''
def box(x,y,w,h,title,lines=(),k='host',fs=15,ls=13):
    f,s=STY[k]; dash=' stroke-dasharray="5 4"' if k=='val' else ''
    n=len(lines); hh=fs*1.25+n*ls*1.42; ty=y+h/2-hh/2+fs
    b=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{f}" stroke="{s}" stroke-width="1.5"{dash}/>'
    b+=T(x+w/2,ty,title,fs,INK,'middle',700)
    for i,t in enumerate(lines): b+=T(x+w/2,ty+fs*.4+ls*1.42*(i+1),t,ls,SEC,'middle')
    return b
def arw(d,k='',lab=None,lx=0,ly=0,anchor='middle'):
    c={'':'#5b6675','r':'#d03b3b','g':'#0a8a3a'}[k]; m={'':'ar','r':'arr','g':'arg'}[k]
    b=f'<path d="{d}" fill="none" stroke="{c}" stroke-width="1.8" marker-end="url(#{m})"/>'
    if lab: b+=T(lx,ly,lab,13,c if k else SEC,anchor,600)
    return b
def grp(x,y,w,h,t): return f'<rect class="gen" x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="none" stroke="#9aa4b2" stroke-width="1.4" stroke-dasharray="6 5"/>'+T(x+14,y+20,t,13,SEC,'start',700)
def D(w,h,b,lab): return svg(w,h,MK+b,lab,'diagram')

def planner_loop():
    b=box(10,70,150,84,'조립체 CAD',('부품 모양·위치','고정 부품 1개'),'val')
    b+=box(212,70,170,84,'① 다음 행동 선택',('어느 부품을','어느 방향으로'),'llm')
    b+=box(434,70,170,84,'② 가능한지 확인',('걸리는가','무너지는가'),'phys')
    b+=box(656,70,150,84,'③ 상태 갱신',('부품을 제거','남은 모양이 바뀜'),'host')
    b+=box(850,70,140,84,'분해 순서',('(부품, 방향)','목록'),'val')
    b+=arw('M160 112H210')+arw('M382 112H432')+arw('M604 112H654','g','통과',629,102)+arw('M806 112H848','','끝',827,102)
    b+=arw('M519 70V30H297V68','r','거절: 다른 행동을 고른다',408,22)
    b+=arw('M731 154V200H297V156','','남은 부품이 있으면 반복',626,192)
    b+=box(212,236,392,52,'④ 경험 저장 (planner마다 다르다)',(),'skill',15)+arw('M519 154V234','','',0,0)+arw('M250 236V156','','',0,0)
    b+=T(620,268,'저장하지 않음 / 모델 가중치 / 텍스트 파일',13.5,SEC)
    return D(1000,300,b,'disassembly planner의 공통 흐름')

def relgraph():
    b=box(20,30,100,44,'바퀴 3',(),'val',14)+box(20,128,100,44,'바퀴 4',(),'val',14)+box(210,79,100,44,'차축 1',(),'val',14)
    b+=arw('M120 52H165V98H208')+arw('M120 150H165V106H208')+T(165,200,'먼저 빼야 하는 관계',13,SEC,'middle')
    return D(330,214,b,'관계 graph의 예: 바퀴 3과 바퀴 4를 차축 1보다 먼저 빼야 한다')

def tree():
    b=''; tw,th=118,80; xs=[6+k*145 for k in range(7)]; y=24
    act=['차축 0','바퀴 2','바퀴 3','바퀴 4','차축 1','바퀴 5']; rej=[('거절 6회','모두 위로 시도','→ 걸림'),('거절 1회','차축 1 → 옆','→ 바퀴가 떨어짐'),('거절 1회','차축 1 → 옆','→ 바퀴가 떨어짐'),('거절 7회','충돌 5회','불안정 2회'),None,None,None]
    for k in range(7):
        b+=f'<rect x="{xs[k]}" y="{y}" width="{tw}" height="{th}" rx="8" fill="#fff" stroke="#9aa4b2"/><image href="{uri(f"sb_{k}.png")}" x="{xs[k]+1}" y="{y+1}" width="{tw-2}" height="{th-2}" preserveAspectRatio="xMidYMid slice"/>'+T(xs[k]+tw/2,y+th+17,f'{7-k}부품'+(' (끝)' if k==6 else ''),12.5,SEC,'middle',600)
        if k<6: b+=arw(f'M{xs[k]+tw+1} {y+th/2}H{xs[k+1]-2}','g')+T(xs[k]+tw+13.5,y-7,act[k],12,'#0a8a3a','middle',700)
        if rej[k]: b+=arw(f'M{xs[k]+tw/2} {y+th+24}V158','r')+box(xs[k]-2,160,tw+4,72,rej[k][0],rej[k][1:],'bad',14,12)
    b+=T(600,186,'막힌 가지는 같은 상태에서 다시 시도할 필요가 없다.',13,SEC)+T(600,208,'모든 가지가 막히면 이전 상태로 되돌아가 다른 행동을 시도한다',13,SEC)+T(600,229,'(backtracking).',13,SEC)
    return D(1000,246,b,'분해 tree: 상태가 node, 행동이 가지')

def memory_where():
    b=grp(8,8,484,204,'ASAP: 경험이 모델 가중치에 있다')+grp(508,8,484,204,'이 연구: 경험이 텍스트 파일에 있다')
    b+=box(26,56,128,70,'조립체 1,906개',('simulation으로 만든','순서 label 6,368개'),'val',14,12)+box(182,56,120,70,'GNN 학습',('V100 GPU 5시간',),'host',14,12)+box(330,56,144,70,'학습된 가중치',('다음 부품을 예측',),'val',14,12)
    b+=arw('M154 91H180')+arw('M302 91H328')+box(182,150,292,44,'다음 부품 선택 → DFS + 물리 simulation',(),'host',13.5)+arw('M402 126V148')
    b+=box(526,56,128,70,'1차 시도 기록',('검사 결과 3회분',),'val',14,12)+box(682,56,120,70,'SKILL.md 작성',('모델 호출 1회',),'llm',14,12)+box(830,56,144,70,'SKILL.md',('사람이 읽고','고칠 수 있음'),'skill',14,12)
    b+=arw('M654 91H680')+arw('M802 91H828')+box(682,150,292,44,'LLM이 읽고 행동 선택 → 물리 검사',(),'llm',13.5)+arw('M902 126V148')
    return D(1000,222,b,'경험을 저장하는 위치의 차이')

def check_flow():
    b=box(8,60,128,92,'행동 1개',('(바퀴 2, +x)',),'val')
    b+=grp(160,18,430,176,'경로 충돌 검사: 원본 mesh')+box(178,60,180,92,'길을 따라 옮김',('1 mm 이하 간격','남은 부품 밖 + 15 mm까지'),'phys',14.5,12.5)+box(392,60,180,92,'겹치는가',('원본 삼각형 mesh','허용 침투 0.2 mm'),'phys',14.5,12.5)
    b+=grp(612,18,262,176,'안정성 검사: convex hull 묶음')+box(630,60,226,92,'1.5초 계산 (MuJoCo)',('중력·마찰 0.5','이동 5 mm·회전 5°','속도 0.02 m/s·침투 1 mm'),'phys',14.5,12.5)
    b+=box(898,60,94,92,'통과',('제거 확정',),'good')
    b+=arw('M136 106H176')+arw('M358 106H390')+arw('M572 106H628','g','안 겹침',600,96)+arw('M856 106H896','g')
    b+=box(392,222,180,50,'경로 충돌 → 거절',(),'bad',14.5)+arw('M482 152V220','r')+box(630,222,226,50,'불안정 → 거절',(),'warn',14.5)+arw('M743 152V220','r')
    b+=T(10,240,'거절도 검사 1회로 센다.',13,SEC)+T(10,261,'같은 상태의 같은 거절은 다시 세지 않는다.',13,SEC)
    return D(1000,284,b,'물리 검사 1회의 흐름')

def sampling():
    b=T(8,20,'① 길을 따라 1 mm 이하 간격으로 위치를 확인한다',14.5,INK,'start',700)
    for k in range(9):
        x=40+k*44; b+=f'<rect x="{x}" y="70" width="64" height="44" rx="6" fill="{"#d9e7fb" if k else "#2a78d6"}" stroke="#2a78d6" stroke-width="1" opacity="{1 if k in (0,8) else .5}"/>'
    b+=f'<path d="M84 62V56H128V62" fill="none" stroke="#7b8494"/>'+T(106,50,'≤ 1 mm',12.5,SEC,'middle')+arw('M40 132H460','','이동 방향',250,151)
    ox=560; b+=T(ox,20,'② 삼각형마다 최대 21개 점으로 파고든 깊이를 잰다',14.5,INK,'start',700)
    b+=f'<polygon points="{ox+30},120 {ox+170},120 {ox+100},40" fill="#eaf2fd" stroke="#2a78d6" stroke-width="1.5"/>'
    for x,y in ((30,120),(170,120),(100,40),(100,120),(65,80),(135,80),(100,93)): b+=f'<circle cx="{ox+x}" cy="{y}" r="5" fill="#2a78d6" stroke="#fff" stroke-width="1.5"/>'
    b+=T(ox+100,146,'표면의 점 7개',12.5,SEC,'middle')
    for k,(d,t) in enumerate((('0 mm','표면'),('0.2 mm','허용 침투 깊이'),('1 mm','안쪽'))):
        y=52+k*32; b+=f'<circle cx="{ox+220}" cy="{y}" r="5" fill="#2a78d6"/>'+T(ox+234,y+5,f'{d} ({t})',13,SEC)
    b+=T(ox+220,146,'점 7개 × 깊이 3단계',12.5,SEC)
    return D(1000,156,b,'경로 충돌 검사의 표본 방식')

def deliver():
    b=grp(8,8,450,200,'모델 호출 1: 읽기')+grp(476,8,516,200,'모델 호출 2: 실행')
    b+=box(24,50,190,74,'목록만 전달',('SKILL.md의 이름과','한 줄 소개'),'skill',14.5,12.5)+box(252,50,188,74,'LLM',('읽을 SKILL.md를 요청',),'llm',14.5,12.5)+arw('M214 87H250')
    b+=box(492,50,160,74,'전문 전달',('SKILL.md 파일 전체',),'skill',14.5,12.5)+box(690,50,120,74,'LLM',('적용할 절차 선택',),'llm',14.5,12.5)+box(848,50,130,74,'응답',('B: code','C: 행동 순위'),'val',14.5,12.5)
    b+=arw('M440 87H490')+arw('M652 87H688')+arw('M810 87H846')
    b+=box(690,148,288,46,'document_plan: 어느 절차를 어떻게 쓰는지',(),'val',13)+arw('M750 124V146')
    b+=T(24,160,'이 실험에서는 목록의 SKILL.md를 모두 읽게 한다.',13,SEC)+T(24,182,'LLM이 스스로 골라 읽는 능력은 평가하지 않는다.',13,SEC)
    return D(1000,218,b,'SKILL.md가 LLM에 전달되는 과정')

def make_s5():
    b=box(6,40,176,96,'① 개발 기록 집계',('물리 검사 3,611회','실제 방향별 통과율'),'host',14.5,12.5)
    b+=box(208,40,176,96,'② LLM이 작성',('gpt-6-luna','근거 수치를 인용'),'llm',14.5,12.5)
    b+=box(410,40,176,96,'③ 형식 검사',('필수 섹션·크기','CAD 이름·부품 번호 금지'),'host',14.5,12.5)
    b+=box(612,40,176,96,'④ LLM 없이 실행',('참고 code로 개발 CAD','5종 중 4종 분해'),'phys',14.5,12.5)
    b+=box(814,40,180,96,'⑤ 개발 검증',('CAD 4종, 24 에피소드','승인 규칙 미달 → 불승인'),'warn',14.5,12.5)
    for x in (182,384,586,788): b+=arw(f'M{x} 88H{x+24}')
    return D(1000,150,b,'범용 SKILL.md S5를 만드는 과정')

def make_note():
    b=grp(6,20,200,224,'1차 시도 기록 3개')
    for i,(t,n) in enumerate((('A','16회'),('B','21회'),('C','36회'))): b+=box(22,52+i*62,168,50,f'1차 {t}: 검사 {n}',(),'val',14)
    b+=box(256,52,214,84,'LLM이 설명을 작성',('막힌 방향, 성공한 순서,','실패했을 때 할 일'),'llm',14.5,12.5)+box(256,160,214,76,'host가 순서를 복사',('검사가 가장 적은 성공 기록','(여기서는 1차 A)'),'host',14.5,12.5)
    b+=arw('M206 94H254')+arw('M206 198H254')
    b+=grp(520,8,240,248,'조립체별 SKILL.md')+box(538,40,204,104,'설명 섹션 6개',('Triggers · Procedure','CODE · GRAPH_DFS','Evidence · Limits'),'skill',14.5,12.5)+box(538,163,204,70,'Recorded sequence',('(부품, 방향) 6개',),'skill',14.5,12.5)
    b+=arw('M470 94H536')+arw('M470 198H536')
    b+=box(812,88,180,92,'2차 시도 B·C',('범용 SKILL.md와','함께 읽는다'),'llm',14.5,12.5)+arw('M760 134H810')
    return D(1000,266,b,'조립체별 SKILL.md를 만드는 과정')

def abc():
    b=''; rows=[('A','기억 없는 기준선',None,'Python code','제한된 실행 환경에서 code 실행'),('B','SKILL.md + code 생성','SKILL.md','Python code','제한된 실행 환경에서 code 실행'),('C','SKILL.md + 순위 + DFS','SKILL.md','행동 순위 목록','고정된 DFS가 순위대로 시도·복원')]
    b+=T(170,20,'입력',13.5,MUT,'middle',700)+T(392,20,'LLM',13.5,MUT,'middle',700)+T(566,20,'LLM의 산출물',13.5,MUT,'middle',700)+T(754,20,'host가 하는 일',13.5,MUT,'middle',700)
    for i,(n,s,sk,out,host) in enumerate(rows):
        y=34+i*104
        b+=T(8,y+42,n,30,INK,'start',800)+T(8,y+66,'',12,SEC)
        b+=box(48,y+(0 if sk else 22),232,38,'관측 JSON (위치·크기·받침 관계)',(),'val',12.5)
        if sk: b+=box(48,y+46,232,36,'SKILL.md 전문',(),'skill',13)
        b+=box(330,y+10,124,62,'gpt-6-luna',('reasoning low',),'llm',14,12.5)+box(496,y+10,140,62,out,(),'val',13.5)+box(678,y+10,168,62,'code 실행' if n!='C' else 'DFS',('제한된 실행 환경',) if n!='C' else ('막히면 되돌아감',),'host',14,12.5)
        b+=arw(f'M280 {y+41}H328')+arw(f'M454 {y+41}H494')+arw(f'M636 {y+41}H676')+arw(f'M846 {y+41}H884')
    b+=f'<rect x="886" y="34" width="106" height="290" rx="10" fill="#fff4e5" stroke="#d08700" stroke-width="1.5"/>'+T(939,160,'물리 검사',15,INK,'middle',700)+T(939,184,'경로 충돌',13,SEC,'middle')+T(939,204,'안정성',13,SEC,'middle')+T(939,232,'세 조건 동일',12.5,SEC,'middle')
    b+=arw('M939 324V352H392V318','','판정 결과를 다음 호출과 다음 행동에 전달',664,346)
    return D(1000,364,b,'A, B, C 구조 비교')

def protocol():
    b=T(8,20,'CAD 1종마다',14.5,INK,'start',700)
    b+=box(8,36,300,92,'1차 시도 (처음 보는 조립체)',('A, B(범용), C(범용)','추가 실험 각 3회, 제출 실험 각 1회'),'llm',14.5,12.5)
    b+=box(350,36,260,92,'조립체별 SKILL.md 작성',('1차 기록 3개 → 파일 1개','모델 호출 1회'),'skill',14.5,12.5)
    b+=box(652,36,340,92,'2차 시도 (같은 조립체를 처음 상태부터)',('B·C + 조립체별 SKILL.md','제출 실험은 대조군(조립체별 없음)도 실행'),'llm',14.5,12.5)
    b+=arw('M308 82H348')+arw('M610 82H650')
    b+=T(8,156,'결과를 보기 전에 code·SKILL.md·CAD·규칙의 hash를 고정한다. 시작한 에피소드는 다시 돌리지 않고 모두 보고한다.',13,SEC)
    return D(1000,168,b,'실험 절차')

def trap():
    b=box(8,30,190,76,'규칙 (S5)',('처음 성공한 방향에','집중한다'),'skill',14.5,12.5)+box(236,30,210,76,'위로 빠지는 부품 제거',('부품 8~9개를 먼저 뺌',),'good',14.5,12.5)+box(484,30,210,76,'부품 0이 갇힘',('옆으로 먼저 빠져야','했던 부품'),'bad',14.5,12.5)+box(732,30,260,76,'제거 → 막힘 → 복원 반복',('복원 149회, 216회','10/11에서 예산 소진'),'warn',14.5,12.5)
    for x in (198,446,694): b+=arw(f'M{x} 68H{x+36}')
    return D(1000,120,b,'개발 검증 03674에서 B가 실패한 과정')
