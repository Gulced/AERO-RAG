"""İsteğe bağlı structured model kıyası; yalnız açık çağrıyla çalışır."""
import argparse,hashlib,json,os,time
from pathlib import Path
from src.config import ROOT,LLM_MODEL,GENERATION_PARAMETERS
from src.sequential import SequentialEngine
from .llama_comparison import MODEL_8B,QUESTIONS,context_for

OUT=ROOT/'results/llama_structured_comparison.json'
def identity(question,mode,model):
 d={'experiment':'llama-structured-v1-20261126','question':question,'mode':mode,'model':model,'parameters':GENERATION_PARAMETERS,'format':'structured'}
 return hashlib.sha256(json.dumps(d,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def save(data):
 t=OUT.with_suffix('.tmp');t.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n');os.replace(t,OUT)
def run(model):
 data=json.loads(OUT.read_text()) if OUT.exists() else {'experiment_id':'llama-structured-v1-20261126','attempts':[]}
 if data.get('experiment_id')!='llama-structured-v1-20261126': raise ValueError('Başka deney dosyası korunuyor')
 engine=SequentialEngine(model=model)
 for q in QUESTIONS:
  for mode in ('baseline','reranked_rag'):
   key=identity(q,mode,model)
   if any(a.get('key')==key and a.get('status')=='completed' for a in data['attempts']):print('ATLANDI',model,mode,q,flush=True);continue
   chunks=context_for(q,mode); print('ÇALIŞIYOR',model,mode,q,flush=True)
   try:
    r=engine.answer(q,mode,fixed_chunks=chunks,structured=True)
    value=r.get('validation',{}).get('data');claims=value.get('claims',[]) if isinstance(value,dict) else []
    echo=[i for i,c in enumerate(claims) if isinstance(c,dict) and isinstance(c.get('text'),str) and c['text'].strip().endswith('?')]
    r['qualitative_flags']={'question_like_claim_indexes':echo,'semantic_support':'insan incelemesi yapılmadı','turkish_quality':'insan incelemesi yapılmadı'}
    attempt={'key':key,'status':'completed','model':model,'question':q,'mode':mode,'result':r}
   except BaseException as exc: attempt={'key':key,'status':'failed','model':model,'question':q,'mode':mode,'error':f'{type(exc).__name__}: {exc}'}
   data['attempts'].append(attempt);data['status']='in_progress';save(data)
   if attempt['status']!='completed': return 1
   if r.get('memory_alert'): data['status']='stopped_memory_pressure';save(data);return 1
 data['status']='model_completed';save(data);return 0
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--model',choices=[LLM_MODEL,MODEL_8B],required=True);a=p.parse_args();raise SystemExit(run(a.model))
