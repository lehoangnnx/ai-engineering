"""Offline checks on the public FIELD records, no model downloads."""
import argparse
import json
from pathlib import Path

DIR = Path(__file__).resolve().parents[1] / 'projects' / 'field'


def check(reports):
    for project,report in reports.items():
        assert report['project']==project and report['elapsed_s']>0
        print(project,report['revision'][:12])
    data = {k:report["result"] for k,report in reports.items()}
    a = data['D1']
    assert a['sources']==['S1','S2'] and a['partial_roles']==a['after_revocation']=='blocked'
    b = data['D2']
    assert b['states']==['stale','denied','recorded'] and b['replays']==2
    assert b['ledger']==[['R7',2,2150000]] and b['outbox']==1
    c = data['D3']
    assert c['ledger']==[['valid',1430]] and c['offset']['decision']=='review_line'
    assert c['missing']['decision']=='review_shape'
    d = data['D4']
    assert d['rls'] and (d['bad_join'],d['correct_total'])==(330,240)
    rows=d['decisions']
    correct=sum(r['route']==r['expected'] for r in rows)
    missed=sum(r['route']=='review' and r['expected']!='review' for r in rows)
    wrong=sum(r['route']!='review' and r['route']!=r['expected'] for r in rows)
    assert not wrong
    assert any(r['rows'] for r in rows)
    assert all((r['route']=='review') == (not r['rows']) for r in rows)
    e=data['D5']
    assert len(e['baseline_failures'])==3 and e['tests_passed']==4
    assert e['attempts'][-1][1]==[] and e['decision']=='ready_for_human_review'
    assert e['grid_passed']==1250
    f=data['D6']
    assert f['cancelled_seconds']>0 and f['stale_chunks_rejected']==1
    assert min(f['received_packets'])>0 and f['transcript'] and f['reply_asr']
    sessions=[f,f["slow"],f["gb"]]
    audit=f["rescore"]["results"]
    assert len(audit)==len(sessions)
    for call, row in zip(sessions,audit):
        assert call["stale_chunks_rejected"]==1 and call["cancelled_seconds"]>0
        assert min(call["received_packets"])>0
        for observed in (call,row):
            metric = observed["reply_wer"]
            assert metric["units"]==len(call["decision"].split())
            assert metric["rate"]==round(metric["edits"]/metric["units"],5)
    g=data['D7']
    assert g['train']+g['test']==100000 and g['inner_cutoff']<g['cutoff']
    assert g['ridge']==int(max(g['validation'],key=g['validation'].get))
    assert all('V02' not in r['top3'] for r in g['search']['rows'])
    for label in ('lexical','dense','rrf'):
        hits=sum(r[label]==r['gold'] for r in g['search']['rows'])
        assert hits==g['search']['hits_at_1'][label]
    scores=g['metrics']
    assert all(0<=m['recall10']<=1 and 0<=m['ndcg10']<=1 for m in scores.values())
    print('Graph answer:',a['answer'])
    print(f'SQL routing: {correct}/{len(rows)}, missed={missed}, wrong execution={wrong}')
    print('Coding attempts:',len(e['attempts']),'fallback:',e.get('fallback_count'))
    print('Voice input intent:',[call['order_intent'] for call in sessions])
    for model,records in (('tiny',sessions),('small.en',audit)):
        print('Response WER',model,[entry['reply_wer']['rate'] for entry in records])
    print('Search Hit@1:',g['search']['hits_at_1'])
    print('NDCG@10 change EASE minus popularity:',
          round(scores['ease']['ndcg10']-scores['popularity']['ndcg10'],5))
    print('Verified seven project records')


if __name__=='__main__':
    if not __debug__:
        raise SystemExit("Use Python without -O")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,help='Directory with D1.json through D7.json')
    args=parser.parse_args()
    if args.out:
        current={f'D{i}':json.loads((args.out/f'D{i}.json').read_text()) for i in range(1,8)}
    else:
        current=json.loads((DIR/'runs.json').read_text(encoding='utf8'))['verified']
    check(current)
