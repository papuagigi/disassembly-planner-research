"""Build docs/project_report/planner_figures.html (gallery of disassembly-planner figures found in papers).

Run from docs/project_report/source:
    <venv python> -B planner_figures.py ../planner_figures.html
CC BY figures are embedded as base64; other figures are only linked to their original server.
"""
import base64
import io
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
P = HERE / 'img' / 'papers'


def uri(path, width=1400):
    im = Image.open(path).convert('RGB')
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, format='PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()


CC = '<span class="tag ok">CC BY 4.0 · PPT에 넣을 수 있음(출처 표기)</span>'
NC = '<span class="tag no">재사용 허가 없음 · 보기만 하고, PPT에는 다시 그려서 사용</span>'

UN = '<span class="tag no">재사용 조건을 확인하지 못함 · 보기만 하고, PPT에는 다시 그려서 사용</span>'


def fig(img, alt, look, ours, src, cc, remote=False, link=None, cls=''):
    tag = CC if cc else NC
    if remote:
        body = (f'<a href="{link}"><img class="{cls}" src="{img}" alt="{alt}"></a>'
                '<p class="cap">원문 서버에서 바로 불러온 그림이다. 이 파일에는 복사하지 않았다. '
                f'보이지 않으면 <a href="{link}">원문 그림</a>을 연다.</p>')
    else:
        body = f'<a href="{link}"><img class="{cls}" src="{uri(P / img)}" alt="{alt}"></a>'
    return (f'<figure>{body}<figcaption><b>볼 곳.</b> {look}<br><b>우리와의 관계.</b> {ours}<br>'
            f'<b>위치.</b> {src}<br>{tag}</figcaption></figure>')


def link_only(look, ours, src, cc=False):
    return (f'<div class="qa"><p><b>볼 곳.</b> {look}<br><b>우리와의 관계.</b> {ours}<br>'
            f'<b>위치.</b> {src}<br>{CC if cc else UN}</p></div>')


AX = 'https://arxiv.org/html/'
S = []
S.append('''
<h1>기존 disassembly planner의 구조 그림</h1>
<p class="sub">논문에서 찾아 직접 열어 본 그림과 그 위치</p>
<p class="meta">정리일 2026-11-25 · 그림 13개의 license를 확인했다 · 우리 실험 결과는 들어 있지 않다</p>
<section class="summary"><dl>
<dt>전형적인 구조</dt><dd>조립 상태(CAD) → 뺄 부품 고르기 → 물리 검사(빠지는 길, 남은 것의 안정성) → 통과하면 다음 상태, 실패하면 다른 부품. 이 loop를 부품이 다 빠질 때까지 반복한다. ASAP의 Fig. 2와 Algorithm 1이 이 구조를 그대로 보여 준다.</dd>
<dt>가장 닮은 그림</dt><dd>LLM 없는 planner: von Arx 2026 Fig. 1(그림 1), ASAP Fig. 2(그림 2). LLM을 쓰는 planner: Slezák 2026 Fig. 1·Fig. 3(그림 8·9). 경험을 기록해 다시 쓰는 구조: ASPIRE Fig. 1(그림 13).</dd>
<dt>PPT 사용</dt><dd>그림 13개 중 CC BY 그림 8개는 출처를 적고 넣을 수 있다. 나머지 5개와 AND/OR graph 그림은 보기만 하고 다시 그려야 한다.</dd>
<dt>주의할 선행 연구</dt><dd>SBDP(그림 4)는 막힌 방향을 상태별로 기록해 같은 검사를 건너뛴다. 조건 C의 conditional graph와 같은 발상이므로 발표에서 인용해야 한다.</dd>
</dl></section>
<nav class="flow"><a href="#s1">1. 전형적인 planner</a><span>→</span><a href="#s2">2. 우리와 닮은 LLM planner</a><span>→</span><a href="#s3">3. 구조 비교표</a><span>→</span><a href="#s4">4. 발표에 쓸 조합</a><span>→</span><a href="#s5">5. 확인하지 못한 자료</a></nav>
''')

S.append('<h2 id="s1">1. 전형적인 disassembly planner</h2>'
         '<p>먼저 LLM이 순서를 정하지 않는 planner를 본다. 앞의 네 그림은 우리와 같은 문제(CAD mesh를 넣고 부품을 하나씩 빼는 순서를 찾기)를 푼다.</p>')
S.append('<h3>1-1. 입력부터 출력까지 한 장으로: von Arx 2026</h3>')
S.append(fig('vonarx2026_fig1.png', 'von Arx 2026 pipeline',
             '오른쪽 위 <b>Sequencing</b> 상자. <b>Part Selection</b>(뺄 부품 고르기)과 <b>Simulation</b>(물리 검사)이 화살표로 오간다. 아래에는 불안정할 때 돌려주는 feedback과 완성된 설명서가 있다.',
             '입력이 mesh뿐이고, 부품마다 빠지는 길과 안정성을 simulator로 검사하는 점이 같다. 이 논문은 ASAP 공개 code로 검사하고, 우리는 FCL과 MuJoCo로 따로 검사한다. 다른 점: 부품 순위를 LLM이 아니라 cost 함수가 매긴다. 읽은 부분(3.3절)에는 다음 시도를 위한 기록이 없다. VLM은 부품 이름, 공구 선택, 설명서 작성에 쓴다.',
             'von Arx, Schlafly, Fuge, <i>End-to-End Autonomous Generation of Human Assembly Plans</i>, <a href="https://arxiv.org/abs/2610.09781">arXiv 2610.09781</a>, <b>Figure 1(PDF 2쪽)</b>. 그림 속 IKEA 모델의 별도 license는 확인하지 않았다.',
             True, link='https://arxiv.org/pdf/2610.09781'))
S.append('<h3>1-2. 탐색 tree: ASAP</h3>')
S.append(fig(AX + '2309.16909v2/figures/SearchTree.png', 'ASAP disassembly tree',
             '위가 완성된 조립체다. 아래로 갈수록 부품이 하나씩 빠진다. <b>초록 선</b>은 가능한 동작, <b>빨간 선</b>은 불가능한 동작이다.',
             '우리가 쓰는 CAD의 출처이고 문제 설정이 가장 가깝다. 바로 다음 쪽의 <b>Algorithm 1</b>이 SelectPart → CheckAssemblable(길) → CheckStable(안정성) → 실패하면 다음 후보의 순서를 적는다. DFS를 쓰는 점은 조건 C와 같다. 다른 점: 부품 순위를 기하 규칙이나 학습한 GNN(Fig. 3)이 매긴다.',
             'Tian et al., <i>ASAP</i>, ICRA 2024, <a href="https://arxiv.org/html/2309.16909v2">arXiv 2309.16909</a>, <b>Fig. 2(2쪽), Algorithm 1과 Fig. 3(3쪽)</b>. 작업 공간의 <code>references/papers/disassembly/ASAP_….pdf</code>에도 있다.',
             False, True, 'https://arxiv.org/html/2309.16909v2/figures/SearchTree.png', 'mid'))
S.append('<h3>1-3. 분해 순서를 뒤집어 조립 순서로: Assemble Them All</h3>')
S.append(fig(AX + '2211.03977v1/overview_v3.png', 'Assemble Them All overview',
             '왼쪽 입력 조립체에서 부품을 Step 1·2·3으로 하나씩 빼고(위), 그 순서를 뒤집어 조립한다(아래).',
             '가장 읽기 쉬운 개요 그림이다. 다른 점: 중력과 안정성을 보지 않고, 부품을 무작위로 고른다(ASAP 논문 2쪽·5쪽의 설명).',
             'Tian et al., <i>Assemble Them All</i>, SIGGRAPH Asia 2022, <a href="https://arxiv.org/html/2211.03977v1">arXiv 2211.03977</a>, <b>Figure 3</b>.',
             False, True, AX + '2211.03977v1/overview_v3.png'))
S.append('<h3>1-4. 막힌 방향을 기록하는 순서도: State-Based Disassembly Planning(SBDP)</h3>')
S.append(fig(AX + '2501.05156v2/flowchart_edit_version_for_TP_Check.png', 'SBDP flow chart',
             '왼쪽 위에서 시작한다. 후보를 꺼내고 → 물리 simulation을 하고 → 빠졌는지 판정한다. 부딪히면 <b>DBG</b>(Directional Blocking Graph, 어느 부품이 어느 방향을 막는지 적은 graph)를 갱신한다(파란 상자). 노란 마름모에서 이 기록을 보고 검사를 건너뛴다.',
             '<b>조건 C의 conditional graph와 가장 가까운 선행 연구다.</b> 상태별로 막힘을 기록해 필요 없는 simulation을 피한다. 다른 점: 중력과 마찰을 생략하고, LLM을 쓰지 않는다. 기록을 다음 실행에 넘기는 단계는 이 그림에 없다.',
             'Lei, Lipovetzky, Ehinger, <i>State-Based Disassembly Planning</i>, <a href="https://arxiv.org/html/2501.05156v2">arXiv 2501.05156</a>, <b>Figure 3</b>(순서도), <b>Figure 2</b>(DBG 예시).',
             False, True, AX + '2501.05156v2/flowchart_edit_version_for_TP_Check.png'))
S.append('<h3>1-5. module을 나눈 구조도: GLARE</h3>')
S.append(fig(AX + '2609.17263v1/figure_1_framework_architecture.png', 'GLARE architecture',
             'CAD model에서 시작해 <b>Geometric Disassembly Planner</b>(빼는 방향 찾기)와 <b>Symbolic Sequence Planner</b>(순서 만들기)가 서로 오가고, 마지막에 <b>Sequence Optimizer</b>가 순서를 고른다.',
             'planner를 module로 나눈 전형적인 상자 그림이다. ASAP test dataset으로 비교했다. 다른 점: 안정성을 아직 보지 않는다(논문 한계 절에 적혀 있다).',
             'Harlacher, Friedrich, <i>CAD-Based Relation Learning and Geometric-Symbolic Planning for Robotic Assembly</i>, <a href="https://arxiv.org/html/2609.17263v1">arXiv 2609.17263</a>, <b>Figure 1</b>(구조), <b>Figure 5</b>(순서도).',
             False, True, AX + '2609.17263v1/figure_1_framework_architecture.png'))
S.append('<h3>1-6. 분해와 조립의 관계, 고전적인 표현</h3>')
S.append(fig('daneshmand2021_fig3.png', 'Disassembly sequence planning illustration',
             '파란 화살표(오른쪽 → 왼쪽)가 분해 순서 계획, 빨간 화살표가 조립 순서 계획이다. 가운데에 부품 p1~p4가 빠지는 순서가 있다.',
             '처음 보는 청중에게 "분해 순서 계획이 무엇인가"를 보여 주기 좋다. planner 안의 구조는 보여 주지 않는다.',
             'Daneshmand et al., <i>Industry 4.0 and Prospects of Circular Economy: A Survey of Robotic Assembly and Disassembly</i>, <a href="https://arxiv.org/html/2106.07270v1">arXiv 2106.07270</a>, <b>Fig. 3</b>. 같은 논문 <b>Fig. 2</b>는 분야 전체 그림이지만 다른 논문에서 가져온 그림이라 넣지 않았다.',
             True, link=AX + '2106.07270v1/Main_1.png'))
S.append(link_only('상자 하나가 남은 부품 묶음이고, 화살표 한 쌍이 "이렇게 나눈다"는 뜻이다(<b>AND/OR graph</b>). 가능한 분해 순서를 graph 하나에 모두 담는다.',
                   '고전적인 표현이다. 부품이 늘면 조합이 폭발한다(Guo et al. PDF 4쪽의 설명). 그래서 우리는 graph 전체를 만들지 않고 필요한 상태만 검사한다.',
                   'Homem de Mello, Sanderson, <i>AND/OR Graph Representation of Assembly Plans</i>, AAAI 1986, <b>Figure 4(1116쪽)</b>, <a href="https://cdn.aaai.org/AAAI/1986/AAAI86-184.pdf">PDF</a>. 같은 종류의 그림: Guo et al., <i>Disassembly Sequence Planning: A Survey</i>, IEEE/CAA JAS 2021, <b>Fig. 6(1311쪽, PDF 4쪽)</b>, 작업 공간 <code>references/papers/disassembly/Disassembly Sequence Planning_ A Survey.pdf</code>.'))
S.append(fig(AX + '2601.14998v1/images/block_diagram.png', 'eGRAP block diagram',
             '위에서 아래로 인식 → 부품 graph → 순서 생성(위상 정렬) → 로봇 팔 배정 → 전체 분해.',
             '로봇 실행까지 이어지는 전형적인 순서다. 우리는 이 가운데 "순서 생성"만 다룬다. 다른 점: 순서 규칙을 graph에 미리 담고, 순서마다 물리 검사를 하지는 않는다(그림 기준).',
             'Das, Koskinopoulou, <i>eGRAP</i>, <a href="https://arxiv.org/html/2601.14998v1">arXiv 2601.14998</a>, <b>Fig. 2</b>.',
             False, True, AX + '2601.14998v1/images/block_diagram.png', 'sm'))

S.append('<h2 id="s2">2. 우리와 닮은 LLM planner</h2>'
         '<p>앞 절의 planner는 규칙이나 학습한 모델이 순서를 정한다. 아래 그림은 LLM이 그 자리에 들어간 구조다.</p>')
S.append('<h3>2-1. LLM과 MuJoCo 안정성 검사: Slezák 2026</h3>')
S.append(fig('slezak2026_fig1.png', 'Slezak 2026 system architecture',
             '가운데 <b>LLM Agents</b>. Foreman Agent는 문서화된 해체 절차를 찾아 오고(RAG), <b>Stability Agent는 MuJoCo</b>로 안정성을 검사하고, Planner Agent가 동작 순서를 만든다.',
             'LLM + 절차 지식 + MuJoCo 안정성 검사의 조합이 우리와 가장 닮았다. 성공한 순서를 지식에 추가하는 점은 조립체별 SKILL.md와 비슷하다. 다른 점: 대상이 목조 구조물의 사람·로봇 협업이고, 평가는 시연 시나리오 3개다.',
             'Slezák et al., <i>Human–robot collaboration in building disassembly: a multi-agent LLM architecture</i>, Construction Robotics 2026, <a href="https://link.springer.com/article/10.1007/s41693-026-00189-x">doi 10.1007/s41693-026-00189-x</a>, <b>Fig. 1</b>.',
             True, link='https://link.springer.com/article/10.1007/s41693-026-00189-x'))
S.append(fig('slezak2026_fig3.png', 'Slezak 2026 stability simulation',
             '오른쪽 상자. "기둥 II를 빼라" → MuJoCo에서 무너짐 → "불안정, 받침 보가 필요하다"를 되돌려 준다.',
             '우리 판정 가운데 "불안정"을 그대로 보여 주는 장면이다. 우리 GIF(무너지는 장면)와 나란히 놓을 수 있다.',
             '같은 논문 <b>Fig. 3</b>.', True, link='https://link.springer.com/article/10.1007/s41693-026-00189-x'))
S.append('<h3>2-2. LLM이 순서를 만들고 다른 LLM이 검사: Erdogan 2026</h3>')
S.append(fig('../intent_fig1.png', 'Erdogan 2026 LLM pipeline',
             '위에서 카메라 인식 결과가 글로 바뀐다. 가운데 LLM 여러 개가 순서를 만들고, Verifier LLM이 합치며, 합의가 없으면 다시 계산한다.',
             'LLM이 만든 순서를 검사하고 되돌리는 구조가 닮았다. 다른 점: 검사를 LLM과 규칙이 하고, 그림에 물리 검사 단계가 없다.',
             'Erdogan et al., <i>Intent-driven LLM ensemble planning for flexible multi-robot manipulation</i>, Frontiers in Robotics and AI 2026, <b>Figure 1(3쪽)</b>, <a href="https://arxiv.org/html/2510.17576v1">arXiv 2510.17576</a> Fig. 1. 작업 공간 <code>references/papers/disassembly/Intent-driven….pdf</code>.',
             True, link=AX + '2510.17576v1/Figures/LLM_Pipeline_Last.png', cls='mid'))
S.append('<h3>2-3. CAD를 읽고 절차 지식을 찾는 LLM: ACT-FLEX</h3>')
S.append(fig('actflex2026_fig1.png', 'ACT-FLEX architecture',
             '왼쪽 위 CAD에서 시작한다. VLM이 할 일을 뽑고, LLM이 절차를 만들고, 오른쪽 아래에서 로봇 동작 계획(TAMP)으로 바뀐다. 회색 <b>Knowledge Library</b>는 이번 구현에서 쓰지 않았다.',
             '"CAD + LLM + 절차 지식"이라는 상자 배치가 닮았다. 다른 점: 논문은 내부 simulation이 없다고 적었다. 우리는 모든 동작을 물리 검사로 확인한다.',
             'Ajraou et al., <i>ACT-FLEX</i>, Robotics and Computer-Integrated Manufacturing 101 (2026) 103277, <a href="https://eprints.whiterose.ac.uk/id/eprint/239313/">저자 원고</a>, <b>Figure 1(PDF 19쪽)</b>.',
             True, link='https://eprints.whiterose.ac.uk/id/eprint/239313/'))
S.append('<h3>2-4. 장기 기억과 단기 기억: Li 2026</h3>')
S.append(fig('li2026_fig2.png', 'Li 2026 long short-term memory planner',
             '가운데 <b>long short-term memory layer</b>. 장기 기억에는 지식 graph와 skill pool이 있고, LLM이 이를 읽어 PDDL(계획 문제를 적는 언어)을 만든다. 오른쪽에서 실행 결과가 돌아온다.',
             '기억을 장기와 단기로 나눈 점이 범용 SKILL.md와 조립체별 SKILL.md의 구분과 비슷하다. 다른 점: 기억이 지식 graph와 PDDL이고, 배터리 실물 분해가 대상이다.',
             'Li, Zhang, Si, Bao, <i>A Robotic Disassembly Planning Method for Retired Batteries Based on a Long Short-Term Memory Collaborative Framework</i>, Symmetry 2026, 18(6), 981, <a href="https://www.mdpi.com/2073-8994/18/6/981">doi 10.3390/sym18060981</a>, <b>Figure 2</b>. 이 그림은 browser 화면에서 옮겨 해상도가 낮다. PPT에는 원문 그림을 쓴다.',
             True, link='https://www.mdpi.com/2073-8994/18/6/981'))
S.append('<h3>2-5. code를 쓰고 skill로 남기는 구조: ASPIRE</h3>')
S.append(fig('aspire2026_fig1.png', 'ASPIRE system overview',
             '오른쪽 coding agent가 program을 쓰고, 왼쪽 실행 engine이 결과를 돌려준다. 검증된 수정은 아래 <b>Skill Library</b>에 쌓여 다음 과제에 쓰인다.',
             '분해 planner는 아니다. 하지만 "code 생성 → 실행 → 실패 되돌림 → skill 저장"이 우리 B 조건의 1차와 2차 흐름과 가장 닮았다.',
             'Lu et al., <i>ASPIRE: Agentic /Skills Discovery for Robotics</i>, <a href="https://arxiv.org/html/2607.00272v2">arXiv 2607.00272</a>, <b>Figure 1(PDF 2쪽)</b>, skill library는 <b>Figure 3</b>. 작업 공간 <code>references/papers/disassembly/ASPIRE_….pdf</code>.',
             True, link=AX + '2607.00272v2/system_design.png'))

ROWS = [
    ('ASAP', 'CAD mesh', '기하 규칙 또는 GNN, DFS', '길 + 안정성', '다른 부품·가지로 되돌아감', '학습형은 GNN 가중치, 탐색 tree는 같은 계획 안에서만'),
    ('Assemble Them All', 'CAD mesh', '무작위 선택', '길(무중력)', '다른 부품', '확인하지 않음'),
    ('SBDP', 'CAD mesh', '막힘 graph로 만든 평가 함수', '길(중력·마찰 생략)', '막힌 방향을 상태별로 기록', '같은 계획 안에서만'),
    ('GLARE', 'CAD', '방향 탐색 + symbolic planner', '길(안정성 없음)', '다음 부품', '확인하지 않음'),
    ('von Arx 2026', 'CAD mesh + 공구 mesh', 'cost 함수 + beam search(폭 4)', '길 + 공구 접근 + 안정성', '후보 제외, 순서가 없으면 feedback', '같은 계획 안에서 부분 조립체 나누기에 사용'),
    ('Slezák 2026', '3D scan', 'LLM agent + 절차 검색(RAG)', 'MuJoCo 안정성 + MoveIt 로봇 동작 계획', '사람에게 다른 방법을 제안', '성공한 순서를 지식에 추가'),
    ('Erdogan 2026', '카메라 인식 결과(글)', 'LLM 여러 개 + Verifier LLM', '그림에는 없음', '합의가 없으면 다시 계산', '그림에는 없음'),
    ('ACT-FLEX', 'CAD 분해도', 'VLM + LLM', '내부 simulation 없음', '작업이 끝날 때까지 loop 반복', 'Knowledge Library(이번 구현에서 미사용)'),
    ('Li 2026', '사진 + 지시', 'LLM + PDDL + 유전 알고리즘', '계획 conflict 검사(기하 검사 여부는 확인하지 않음)', '실행 feedback', '장기 기억: 지식 graph, skill pool'),
    ('ASPIRE', '로봇 과제', 'coding agent가 쓴 program', '로봇 실행 engine', '실패 기록으로 program 수정', 'skill library(다음 과제에 사용)'),
    ('<b>우리</b>', 'CAD mesh', 'A·B: LLM이 쓴 code / C: LLM 순위 + 고정 DFS', '길 + 안정성', 'A·B: code가 정함 / C: conditional graph + DFS', '조립체별 SKILL.md(다음 시도에 사용)'),
]
S.append('<h2 id="s3">3. 구조 비교표</h2><p>앞의 그림들을 같은 다섯 항목으로 나란히 놓으면 우리 위치가 보인다.</p>'
         '<div class="tw"><table><thead><tr><th>논문</th><th>입력</th><th>순서를 정하는 주체</th><th>물리 검사</th><th>실패했을 때</th><th>기록을 다시 쓰나</th></tr></thead><tbody>'
         + ''.join('<tr><th>' + r[0] + '</th>' + ''.join(f'<td>{c}</td>' for c in r[1:]) + '</tr>' for r in ROWS)
         + '</tbody></table></div>'
         '<div class="ans"><b>해석.</b> 표에서 우리와 가장 가까운 것은 Slezák 2026이다(LLM, MuJoCo 안정성, 성공한 순서를 지식에 추가). 차이는 문제 설정에 있다. 우리는 CAD 부품의 분해 순서를 탐색하고, 성공 여부와 낭비 검사 수를 조건 A·B·C로 비교한다. 이 표는 찾은 논문만 담으므로 발표에서 "최초"라고 쓰지 않는다.</div>')

S.append('''<h2 id="s4">4. 발표에 쓸 조합</h2>
<div class="tw"><table><thead><tr><th>슬라이드에서 할 말</th><th>그림</th><th>쓰는 방법</th></tr></thead><tbody>
<tr><td>분해 순서 계획이 무엇인가</td><td>그림 6(Daneshmand 2021 Fig. 3)</td><td>그대로 넣고 출처 표기</td></tr>
<tr><td>기존 planner는 이렇게 생겼다</td><td>그림 1(von Arx 2026 Fig. 1)</td><td>오른쪽 위 Sequencing 상자만 잘라 넣고 출처 표기</td></tr>
<tr><td>실제로는 이런 tree를 탐색한다</td><td>그림 2(ASAP Fig. 2)</td><td>그대로 넣지 않는다. 프로젝트 이해 보고서의 자동차 CAD 분해 tree(직접 그림)를 쓰고 ASAP을 인용</td></tr>
<tr><td>LLM을 쓰는 planner도 있다</td><td>그림 8·9(Slezák 2026 Fig. 1·3)</td><td>그대로 넣고 출처 표기</td></tr>
<tr><td>우리는 경험을 skill로 남긴다</td><td>그림 13(ASPIRE Fig. 1)</td><td>그대로 넣고 출처 표기</td></tr>
<tr><td>C의 conditional graph와 가까운 연구</td><td>그림 4(SBDP Fig. 3)</td><td>인용하고, 구조는 다시 그린다</td></tr>
</tbody></table></div>
<h2 id="s5">5. 확인하지 못한 자료</h2>
<p>제목과 초록으로는 관련이 깊지만 원문 그림을 열지 못했다. 그림 번호를 적지 않는다.</p>
<ul>
<li>Zhou et al., <i>Disassembly sequence planning: Recent developments and future trends</i>, Proc. IMechE Part B 2019. 분해 방식·모델링·계획 방법으로 나눈 review다. 출판사와 저장소가 자동 접근을 막았다. <a href="https://journals.sagepub.com/doi/full/10.1177/0954405418789975">SAGE 페이지</a>.</li>
<li>Vongbunyong, Kara, Pagnucco, <i>Learning and revision in cognitive robotics disassembly automation</i>, RCIM 34 (2015) 79–94. 첫 분해에서 배운 지식을 다음 분해에서 고쳐 쓰는 연구로, 1차·2차 시도 구조와 닮았다고 <b>추정</b>한다. 유료 논문이고, <a href="https://unsworks.unsw.edu.au/server/api/core/bitstreams/d4d07f21-f61b-4a33-8dc8-2d99dd07fb24/content">UNSW 학위논문</a>은 자동 접근이 막혔다. 학교 도서관으로 열어 볼 가치가 있다.</li>
<li>Ebinger et al., <i>A General and Flexible Search Framework for Disassembly Planning</i>, ICRA 2018. 탐색 방법을 바꿔 끼우는 일반 구조다. <a href="https://parasollab.web.illinois.edu/papers/Ebinger-agafsf-2018/">연구실 페이지</a>.</li>
</ul>
<p class="next">칼럼으로는 Autodesk Research의 <a href="https://www.research.autodesk.com/blog/from-cad-to-robotic-assembly/">From CAD to Robotic Assembly</a>를 확인했다. 그림은 부품의 선후 관계(precedence)를 층으로 나누는 작은 그림 하나다. 같은 연구의 전체 구조는 Fabrica 논문(<a href="https://arxiv.org/html/2506.05168v1">arXiv 2506.05168</a>) <b>Figure 2</b>에 더 자세히 있다(재사용 허가 없음).</p>
''')

CSS = (HERE / 'style.css').read_text(encoding='utf-8') + '''
.tag{display:inline-block;border-radius:999px;padding:2px 11px;font-size:.82rem;font-weight:700;margin-top:6px}
.tag.ok{background:#dff3e3;color:#14532d}.tag.no{background:#fdeceb;color:#8d1f1f}
.summary dl{grid-template-columns:124px 1fr}figure>a{display:block}figure .cap{margin-top:8px}figure img{background:#fff}
'''
body = ''.join(S)
out, n = [], 0
for piece in body.split('<figcaption>'):
    if out:
        n += 1
        out.append(f'<figcaption><b>그림 {n}.</b> ')
    out.append(piece)
html = ('<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>기존 disassembly planner의 구조 그림</title><style>' + CSS + '</style></head><body><main>'
        + ''.join(out) + '</main></body></html>')
Path(sys.argv[1]).write_text(html, encoding='utf-8')
print('figures', n, 'bytes', len(html.encode()))
for i, f in enumerate(__import__('re').findall(r'<figcaption><b>그림 (\d+)\.</b> .*?<b>위치\.</b> (.{0,60})', html, flags=16)):
    print(f)
