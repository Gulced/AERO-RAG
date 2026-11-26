"""Açık komutla küçük gruplar halinde checkpoint'li yerel NLI çalıştırma."""
import fcntl,json,sys
from pathlib import Path
from src.config import ROOT
from src.sequential import run_worker
from src.verification.checkpoint import identity,load_or_create,save
from evaluation.nli_review import scores

DATASETS={'development':ROOT/'evaluation/nli_development.json','rag':ROOT/'results/nli_saved_answer_selection_0bc95b9.json'}

def items_for(path,kind):
    data=json.loads(Path(path).read_text())
    if kind=='development':return data['examples']
    out=[]
    for claim in data['claims']:
        for source in claim['candidate_contexts']:
            if not source.get('text') or not source.get('source_id'):continue
            out.append({'id':claim['id']+':'+source['source_id'],'premise':source['text'],'hypothesis':claim['claim_exact_excerpt'],'question':claim['question'],'claim_id':claim['id'],'source_id':source['source_id'],'source':source,'model_citations':claim['model_citations'],'mode':claim['mode']})
    return out

def execute(kind,group_size=3):
    if kind not in DATASETS or not 1<=group_size<=4:raise ValueError('Geçersiz deney veya grup')
    path=DATASETS[kind]; ident=identity(path,kind,group_size);cp=ROOT/f'results/nli_checkpoint_{kind}_78ce5d9.json'; items=items_for(path,kind)
    if len({x['id'] for x in items})!=len(items):raise ValueError('Örnek kimlikleri tekil değil')
    lock=cp.with_suffix('.lock')
    cp.parent.mkdir(parents=True,exist_ok=True)
    with lock.open('a+') as f:
        try:fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:raise RuntimeError('Bu checkpoint için başka deney çalışıyor')
        state=load_or_create(cp,ident);pending=[x for x in items if x['id'] not in state['results']]
        if not cp.exists():save(cp,state)
        while pending:
            batch=pending[:group_size]
            try:
                result,measurement=run_worker({'stage':'nli_checkpoint','items':batch,'checkpoint_path':str(cp),'identity':ident})
                state=load_or_create(cp,ident);state['groups'].append({'ids':[x['id'] for x in batch],'load_seconds':result['load_seconds'],'elapsed_seconds':result['elapsed_seconds'],'measurement':measurement})
                if measurement.get('memory_alert'):
                    state['status']='stopped_memory';state['reason']='Grup sonrası swap-out güvenlik eşiği';save(cp,state);break
                save(cp,state)
            except Exception as exc:
                state=load_or_create(cp,ident);state['status']='stopped';state['reason']=str(exc);save(cp,state);break
            pending=[x for x in items if x['id'] not in state['results']]
        state=load_or_create(cp,ident);remaining=[x['id'] for x in items if x['id'] not in state['results']]
        if not remaining:
            state['status']='completed';state.pop('reason',None)
            if kind=='development':
                state['metrics']={}
                for lang in ('tr','en'):
                    group=[x for x in items if x['language']==lang]
                    state['metrics'][lang]=scores([x['expected'] for x in group],[state['results'][x['id']]['prediction']['nli_label'] for x in group])
            save(cp,state)
        return {'status':state['status'],'completed':len(state['results']),'total':len(items),'remaining':remaining,'reason':state.get('reason')}

if __name__=='__main__':print(json.dumps(execute(sys.argv[1]),ensure_ascii=False))
