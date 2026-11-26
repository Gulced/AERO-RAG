"""Tek, mevcut korumalı yerel üretim denemesi; sonuç ayrı kaydedilir."""
import datetime,json,time
from pathlib import Path
from src.sequential import run_worker,snapshot
from src.config import ROOT,LLM_MODEL,GENERATION_PARAMETERS
from src.prompts import baseline_messages

def main():
    path=ROOT/'results/economy_direct_probe_9a23604.json'
    if path.exists(): raise RuntimeError('Mevcut sonuç üzerine yazılmaz.')
    report={'test':'A direct guarded generation','question':"SMS'in dört temel bileşeni nelerdir?",'model':LLM_MODEL,'parameters':GENERATION_PARAMETERS,'started_at':datetime.datetime.now().astimezone().isoformat(),'status':'started'}
    start=time.monotonic()
    try:
        report['before']=snapshot()
        result,metrics=run_worker({'stage':'generation','model':LLM_MODEL,'parameters':GENERATION_PARAMETERS,'messages':baseline_messages(report['question'])})
        report.update(status='completed',result=result,metrics=metrics)
    except Exception as exc:
        report.update(status='stopped_or_failed',error_type=type(exc).__name__,reason=str(exc))
    finally:
        try: report['after']=snapshot()
        except Exception as exc: report['after_error']=str(exc)
        report['elapsed_seconds']=time.monotonic()-start
        path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:report.get(k) for k in ('status','reason','elapsed_seconds')},ensure_ascii=False))
if __name__=='__main__': main()
