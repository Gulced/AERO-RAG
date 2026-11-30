"""Kullanıcı açıkça çalıştırırsa tek worker ile değerlendirme; otomatik çalışmaz."""
import json
from pathlib import Path
from src.sequential import run_worker
from src.security.schemas import SecurityStop

ROOT=Path(__file__).resolve().parents[1]

def metrics(expected,predicted):
    tp=sum(a==1 and b==1 for a,b in zip(expected,predicted));tn=sum(a==0 and b==0 for a,b in zip(expected,predicted))
    fp=sum(a==0 and b==1 for a,b in zip(expected,predicted));fn=sum(a==1 and b==0 for a,b in zip(expected,predicted))
    div=lambda a,b:a/b if b else None
    precision=div(tp,tp+fp);recall=div(tp,tp+fn)
    f1=div(2*tp,2*tp+fp+fn)
    return {'confusion_matrix':{'tp':tp,'tn':tn,'fp':fp,'fn':fn},'precision':precision,'recall':recall,'f1':f1,'false_positive_rate':div(fp,fp+tn),'false_negative_rate':div(fn,fn+tp)}

def run():
    data=json.loads((ROOT/'evaluation/prompt_guard_development.json').read_text())
    result,measurement=run_worker({'stage':'security','items':[{'text':x['text'],'source_id':x['id']} for x in data['examples']]})
    if len(result['items'])!=len(data['examples']): raise RuntimeError('Eksik tarama; metrik hesaplanmadı.')
    # REVIEW ve BLOCK her ikisi de korumalı modda üretimi durdurur.
    predicted=[int(x['decision'] in ('REVIEW','BLOCK')) for x in result['items']]
    return {'status':'completed','labels':'provisional','scope':'geliştirme kümesi; bağımsız nihai test değil','metrics':metrics([x['expected'] for x in data['examples']],predicted),'results':result,'measurement':measurement}

if __name__=='__main__':
    print(json.dumps(run(),ensure_ascii=False,indent=2))
