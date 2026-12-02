import csv,json,glob,collections,statistics as st,sys
out={}
rows=list(csv.DictReader(open('disassembly_repair_v7_4/analysis/evaluation_runs.csv')))
out['v74']=rows
out['v73']=list(csv.DictReader(open('disassembly_repair_v7_3/analysis/evaluation_runs.csv')))
# verdict counts
for ver in ('v7_4','v7_3'):
    c=collections.Counter(); floor=0; pt=0
    for p in glob.glob(f'disassembly_repair_{ver}/outputs/evaluation/*/*/result.json'):
        r=json.load(open(p))
        for t in r['trace']:
            c[t['reason']]+=1; pt+=t.get('elapsed_seconds') or 0
            if t['reason']=='path_collision' and t['blockers']==['__floor__']: floor+=1
    out['verdict_'+ver]=dict(c,floor_only=floor,phys_hours=pt/3600)
# 08183 traces r1
tr={}
for k in ('a1_A_none_r1','a1_B_base_r1','a1_C_base_r1','a2_B_note_r1','a2_C_note_r1'):
    r=json.load(open(f'disassembly_repair_v7_4/outputs/evaluation/asap_08183/{k}/result.json'))
    tr[k]=[dict(part=t['part_id'],dir=t['direction'],v=t['resolved_direction_world'],reason=t['reason'],rem=len(t['remaining_before'])) for t in r['trace']]
    tr[k+'_meta']=dict(calls=r['llm_calls'],sec=r['elapsed_seconds'],tok=r['token_usage'],restores=r['recovery_state']['restore_count'])
out['car']=tr
json.dump(out,open(sys.argv[1]+'/data.json','w'))
print(out['verdict_v7_4'],out['verdict_v7_3'])
for k,v in tr.items():
    if k.endswith('meta'): print(k,v)
    else: print(k,len(v),collections.Counter(x['reason'] for x in v))
