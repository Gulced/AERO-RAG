"""8B ilk kısa test; aynı anda ikinci LLM yüklemez."""
import json,time
import ollama
from src.config import GENERATION_PARAMETERS
from src.sequential import SequentialEngine
from .llama_comparison import MODEL_8B,PERF,read,atomic

def main():
 data=read(PERF)
 if any(x.get('mode')=='initial_smoke' and x.get('status')=='completed' for x in data['attempts']): print('İlk test zaten tamamlandı');return 0
 client=ollama.Client();models=client.list().models; match=next((m for m in models if m.model==MODEL_8B),None)
 if match is None: raise RuntimeError('İstenen 8B model henüz bulunamadı')
 details=client.show(MODEL_8B)
 metadata={'model':match.model,'digest':match.digest,'size_bytes':match.size,'details':match.details.model_dump(mode='json') if match.details else None,'model_info':details.modelinfo}
 try:
  params=dict(GENERATION_PARAMETERS);params['num_predict']=64
  result=SequentialEngine(model=MODEL_8B,parameters=params).answer('Merhaba, kısa bir Türkçe selam ver.','baseline')
  ns=result.get('eval_duration_ns');count=result.get('eval_count');result['tokens_per_second']=count*1e9/ns if count is not None and ns else None
  entry={'mode':'initial_smoke','model':MODEL_8B,'status':'completed','metadata':metadata,'result':result}
 except BaseException as exc: entry={'mode':'initial_smoke','model':MODEL_8B,'status':'failed','metadata':metadata,'error':f'{type(exc).__name__}: {exc}'}
 data['attempts'].append(entry);atomic(PERF,data);print(json.dumps(entry,ensure_ascii=False,indent=2),flush=True)
 return 0 if entry['status']=='completed' else 1
if __name__=='__main__': raise SystemExit(main())
