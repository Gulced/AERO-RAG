"""Tek gerçek sıralı sorgu için aşama kayıtları; otomatik tekrar yok."""
import json,os,tempfile,time,datetime
from pathlib import Path
import src.sequential as seq
from src.config import ROOT

QUESTION="SMS'in dört temel bileşeni nelerdir?"

def save(path,data):
    fd,tmp=tempfile.mkstemp(prefix='.system_validation_',dir=path.parent)
    try:
        with os.fdopen(fd,'w') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

def execute(protected=False):
    path=ROOT/('results/system_validation_protected_b9f61c9.json' if protected else 'results/system_validation_rag_b9f61c9.json')
    if path.exists():raise RuntimeError('Önceki doğrulama dosyası korunuyor; üzerine yazılmadı.')
    report={'status':'running','question':QUESTION,'mode':'reranked_rag','protected':protected,'events':[],'stages':[],'started_at':datetime.datetime.now().astimezone().isoformat()};start=time.perf_counter();save(path,report)
    original=seq.run_worker
    def run(request,*args,**kwargs):
        stage=request['stage'];report['current_stage']=stage;save(path,report)
        try: result,measure=original(request,*args,**kwargs)
        except Exception as exc:
            report['stages'].append({'stage':stage,'status':'failed','reason':str(exc)});save(path,report);raise
        report['stages'].append({'stage':stage,'status':'completed','measurement':measure,'result':result});save(path,report)
        return result,measure
    def progress(event):report['events'].append({'event':event,'seconds':time.perf_counter()-start});save(path,report)
    seq.run_worker=run
    try:
        result=seq.SequentialEngine(security_enabled=protected,content_guard_enabled=protected).answer(QUESTION,'reranked_rag',progress=progress)
        report.update(status='completed',result=result)
    except Exception as e:report.update(status='stopped_or_failed',reason=str(e),error_type=type(e).__name__)
    finally:seq.run_worker=original;report['elapsed_seconds']=time.perf_counter()-start;save(path,report)
    return {'status':report['status'],'last_stage':report.get('current_stage'),'reason':report.get('reason'),'elapsed_seconds':report['elapsed_seconds']}

if __name__=='__main__':print(json.dumps(execute(False),ensure_ascii=False))
