"""Her başarılı/başarısız denemeyi atomik kaydeden, devam ettirilebilir deney."""
import hashlib,json,os,sys,time
from pathlib import Path
from src.config import ROOT,LLM_MODEL,GENERATION_PARAMETERS
from src.sequential import SequentialEngine

EXPERIMENT_ID='sequential-v1-20261126'
SEQ=ROOT/'results/sequential_execution_test.json'
MEM=ROOT/'results/sequential_memory_performance.json'
ORACLE=ROOT/'results/oracle_context_test.json'
QUESTIONS=['Tehlike ve risk arasındaki fark nedir?',"SMS'in dört temel bileşeni nelerdir?"]
EXTRA_QUESTIONS=['Havacılıkta Emniyet Yönetim Sistemi (SMS) nedir?','Havacılıkta risk azaltma yöntemleri nelerdir?','İnsan faktörlerinin havacılık emniyetine etkisi nedir?','Aviation Safety ve Aviation Security arasındaki fark nedir?','FAA dokümanlarında 2026 yılına ait toplam uçak kazası sayısı kaçtır?']

def atomic(path,data):
    t=path.with_suffix(path.suffix+'.tmp'); t.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n'); os.replace(t,path)

def key(question,mode):
    identity={'experiment_id':EXPERIMENT_ID,'question':question,'model':LLM_MODEL,'mode':mode,'parameters':GENERATION_PARAMETERS}
    return hashlib.sha256(json.dumps(identity,sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def read(path):
    if path.exists():
        d=json.loads(path.read_text());
        if d.get('experiment_id')!=EXPERIMENT_ID: raise ValueError(f'Farklı deney dosyası korunuyor: {path}')
        return d
    return {'experiment_id':EXPERIMENT_ID,'model':LLM_MODEL,'parameters':dict(GENERATION_PARAMETERS),'attempts':[]}

def completed(document,question,mode):
    k=key(question,mode)
    return any(x['key']==k and x['status']=='completed' for x in document['attempts'])

def run_one(engine,path,question,mode,sources=None):
    d=read(path)
    if completed(d,question,mode): print('ATLANDI:',mode,question,flush=True); return True
    print('ÇALIŞIYOR:',mode,question,flush=True); started=time.time()
    try:
        result=engine.answer(question,mode,oracle_sources=sources)
        attempt={'key':key(question,mode),'status':'completed','question':question,'mode':mode,'started_at_unix':started,'result':result}
    except BaseException as exc:
        attempt={'key':key(question,mode),'status':'failed','question':question,'mode':mode,'started_at_unix':started,'error':f'{type(exc).__name__}: {exc}'}
    d['attempts'].append(attempt); atomic(path,d)
    if attempt['status']=='completed':
        mem=read(MEM); mem['attempts'].append({'key':attempt['key'],'status':'completed','question':question,'mode':mode,'metrics':result['metrics']}); atomic(MEM,mem)
    else: print('DURDURULDU:',attempt['error'],flush=True)
    return attempt['status']=='completed'

def main():
    engine=SequentialEngine()
    # Ensure independent experiment files exist before any heavy operation.
    for path in (SEQ,MEM,ORACLE):
        if not path.exists(): atomic(path,read(path))
    sources={x['question']:x['source'] for x in json.loads((ROOT/'evaluation/oracle_sources.json').read_text())}
    for q in QUESTIONS:
        for mode in ('baseline','rag','reranked_rag'):
            if not run_one(engine,SEQ,q,mode): return 1
        if not run_one(engine,ORACLE,q,'oracle',[dict(sources[q],oracle_status='provisional_unreviewed')]): return 1
    if '--extended' in sys.argv:
        for q in EXTRA_QUESTIONS:
            for mode in ('baseline','rag','reranked_rag'):
                if not run_one(engine,SEQ,q,mode): return 1
    return 0
if __name__=='__main__': raise SystemExit(main())
