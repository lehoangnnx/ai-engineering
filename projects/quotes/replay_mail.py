"""Re-score a public run. No network, no extraction labels sent to the router."""
import json
from pathlib import Path
import re
from mailbench import SAMPLES, baseline, evaluate
from desk import parse


def route(mail, propose, catalog):
    # This exercise assumes a closed catalog and one SKU per message.
    known=set(re.findall(r'\b[\w-]+\b',mail)).intersection(catalog)
    if len(known)!=1:
        return {}
    candidate=baseline(mail) or propose(mail)
    valid=parse(candidate)
    return candidate if valid and valid[0] in known else {}


def replay():
    run=json.loads(Path(__file__).with_name('qwen-run.json').read_text(encoding='utf8'))
    assert set(run['predictions'])=={key for key,_,_ in SAMPLES}
    by_text={text:run['predictions'][key] for key,text,_ in SAMPLES}
    print(run['source'],run['model'])
    print('recorded')
    recorded=evaluate(by_text.__getitem__)
    print('routed')
    routed=evaluate(lambda text:route(text,by_text.__getitem__,{'M8','Z4'}))
    return recorded,routed


if __name__=='__main__':
    replay()
    # New, synthetic counterexample. The candidate before the edit is unambiguous
    # to the pattern but the final quantity has changed.
    text='Lấy 12 hộp M8. Đính chính số lượng thành 120.'
    print('unseen edit',route(text,lambda _: {},{'M8','Z4'}),'expected 120')

