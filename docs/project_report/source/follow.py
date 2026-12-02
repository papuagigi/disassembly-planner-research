import json,glob,re,collections
def rec(path):
    s=open(path).read().split('## Recorded sequence')[1]; return re.findall(r'part `([^`]+)` direction `([^`]+)`',s)
tot=collections.Counter(); bad=[]
for cid in sorted({p.split('/')[-3] for p in glob.glob('disassembly_repair_v7_4/outputs/evaluation/*/*/result.json')}):
    R=rec(glob.glob(f'disassembly_repair_v7_4/memory/notes/{cid}/*/SKILL.md')[0])
    for arm in 'BC':
        for k in (1,2,3):
            r=json.load(open(f'disassembly_repair_v7_4/outputs/evaluation/{cid}/a2_{arm}_note_r{k}/result.json'))
            a=[(x['part_id'],x['direction']) for x in r['actions']]
            q=[(x['part_id'],x['direction']) for x in r['trace']]
            tot['v74',arm,'same_actions']+= a==R; tot['v74',arm,'same_trace']+= q==R; tot['v74',arm,'n']+=1
            if a!=R or q!=R: bad.append((cid,arm,k,len(q),len(R),a==R))
for cid in ('asap_02260','asap_02991','asap_05879','asap_03937'):
    for arm in 'BC':
        for lab,folder in (('S5note_r1',cid+'_S5'),('note_r1',cid),('note_r2',cid)):
            R=rec(glob.glob(f'disassembly_repair_v7_3/memory/notes/{folder}/*/SKILL.md')[0])
            r=json.load(open(f'disassembly_repair_v7_3/outputs/evaluation/{cid}/second_{arm}_{lab}/result.json'))
            a=[(x['part_id'],x['direction']) for x in r['actions']]; q=[(x['part_id'],x['direction']) for x in r['trace']]
            tot['v73',arm,'same_actions']+= a==R; tot['v73',arm,'same_trace']+= q==R; tot['v73',arm,'n']+=1
            if a!=R or q!=R: bad.append((cid,arm,lab,len(q),len(R),a==R))
print(dict(tot)); print(bad)
