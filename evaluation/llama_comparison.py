"""Aynı kaydedilmiş kaynaklarla model kıyası; atomik ve devam ettirilebilir."""
import argparse,hashlib,json,os,time
from pathlib import Path
from src.config import ROOT,LLM_MODEL,GENERATION_PARAMETERS
from src.sequential import SequentialEngine

MODEL_8B='llama3.1:8b-instruct-q4_K_M'
OUT=ROOT/'results/llama_model_comparison.json'
PERF=ROOT/'results/llama_model_performance.json'
EXPERIMENT='llama-model-v1-20261126'
QUESTIONS=['Tehlike ve risk arasındaki fark nedir?',"SMS'in dört temel bileşeni nelerdir?"]
EXTRA=['Havacılıkta Emniyet Yönetim Sistemi (SMS) nedir?','Havacılıkta risk azaltma yöntemleri nelerdir?','İnsan faktörlerinin havacılık emniyetine etkisi nedir?','Aviation Safety ve Aviation Security arasındaki fark nedir?','FAA dokümanlarında 2026 yılına ait toplam uçak kazası sayısı kaçtır?']

def atomic(path,data):
 tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n');os.replace(tmp,path)
def identity(q,mode,model):
 data={'experiment':EXPERIMENT,'question':q,'mode':mode,'model':model,'parameters':GENERATION_PARAMETERS,'format':'free_text'}
 return hashlib.sha256(json.dumps(data,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def read(path):
 if path.exists():
  data=json.loads(path.read_text())
  if data.get('experiment_id')!=EXPERIMENT: raise ValueError(f'Başka deney korunuyor: {path}')
  return data
 return {'experiment_id':EXPERIMENT,'notes':['Aynı önceki kaynaklar, aynı prompt ve üretim ayarları; Llama 3.1/3.2 mimari, sürüm ve quantization bakımından da farklıdır.','Bu sorular gelişim setidir, bağımsız test değildir.'],'attempts':[]}
def context_for(q,mode):
 if mode=='baseline': return None
 name='oracle_context_test.json' if mode=='oracle' else 'sequential_execution_test.json'
 records=json.loads((ROOT/'results'/name).read_text())['attempts']
 record=next(x for x in records if x['status']=='completed' and x['question']==q and x['mode']==mode)
 return record['result']['selected_chunks']
def run(model,extended=False):
 engine=SequentialEngine(model=model)
 for q in QUESTIONS+(EXTRA if extended else []):
  for mode in (('baseline','rag','reranked_rag','oracle') if q in QUESTIONS else ('baseline','rag','reranked_rag')):
   data=read(OUT);k=identity(q,mode,model)
   if any(a['key']==k and a['status']=='completed' for a in data['attempts']):print('ATLANDI',model,mode,q,flush=True);continue
   print('ÇALIŞIYOR',model,mode,q,flush=True);chunks=context_for(q,mode)
   try:
    result=engine.answer(q,mode,oracle_sources=chunks if mode=='oracle' else None,fixed_chunks=chunks if mode in ('rag','reranked_rag') else None)
    eval_ns=result.get('eval_duration_ns'); count=result.get('eval_count');result['tokens_per_second']=count*1e9/eval_ns if count is not None and eval_ns else None
    attempt={'key':k,'status':'completed','model':model,'question':q,'mode':mode,'result':result}
   except BaseException as exc: attempt={'key':k,'status':'failed','model':model,'question':q,'mode':mode,'error':f'{type(exc).__name__}: {exc}'}
   data['attempts'].append(attempt);atomic(OUT,data)
   if attempt['status']!='completed':print('DURDURULDU',attempt['error'],flush=True);return 1
   perf=read(PERF); perf['attempts'].append({'key':k,'status':'completed','model':model,'question':q,'mode':mode,'generation_latency_ms':result['generation_latency_ms'],'total_latency_ms':result['total_latency_ms'],'load_duration_ns':result.get('load_duration_ns'),'eval_duration_ns':result.get('eval_duration_ns'),'eval_count':result.get('eval_count'),'tokens_per_second':result['tokens_per_second'],'ollama_loaded_samples':result.get('ollama_loaded_samples',[]),'metrics':result['metrics']});atomic(PERF,perf)
   if result.get('memory_alert'):
    data['stop_reason']='Bir aşamada sistem genelinde en az 1 GiB swap-out farkı; tamamlanan yanıt korundu ve deney durdu.';atomic(OUT,data);print('DURDURULDU',data['stop_reason'],flush=True);return 1
 return 0
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--model',required=True,choices=[LLM_MODEL,MODEL_8B]);p.add_argument('--extended',action='store_true');a=p.parse_args();raise SystemExit(run(a.model,a.extended))
