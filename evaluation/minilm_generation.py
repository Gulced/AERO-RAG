"""Önceden sıralanmış aynı adaylarla Llama karşılaştırması; reranker yüklemez."""
import json,os,subprocess,sys,time
from pathlib import Path
from src.config import ROOT,LLM_MODEL,OLLAMA_HOST
from src.reranker import memory_snapshot,ensure_memory_safe

OUT=ROOT/'results/minilm_generation_comparison.json'
def save(data):
 t=OUT.with_suffix('.tmp'); t.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n'); os.replace(t,OUT)
def worker():
 from src.rag import AnswerEngine
 from src.llm import OllamaLLM
 data=json.loads((ROOT/'results/minilm_reranker_test.json').read_text()); run=next(r for r in data['runs'] if r.get('status')=='completed' and r['device_requested']=='cpu')
 output={'status':'running','model':LLM_MODEL,'notes':'Aynı önceden kaydedilmiş 10 aday ve aynı RAG promptu/ayarları; reranker ve embedding bu süreçte yüklenmez.','results':[]}; save(output)
 llm=OllamaLLM()
 class Static:
  def __init__(self,hits): self.hits=hits
  def search(self,question,top_k): return self.hits[:top_k]
 try:
  for query in run['queries']:
   for method,hits in [('rag',query['original_candidates']),('reranked_rag',query['reranked'])]:
    print(method,query['question'],flush=True)
    try:
     result=AnswerEngine(llm=llm,retriever=Static(hits)).answer(query['question'],'rag').to_dict()
     result['method']=method; output['results'].append(result)
    except Exception as exc: output['results'].append({'method':method,'question':query['question'],'error':f'{type(exc).__name__}: {exc}'})
    save(output)
  output['status']='completed'; save(output)
 finally:
  try:
   import ollama
   ollama.Client(host=OLLAMA_HOST).generate(model=LLM_MODEL,keep_alive=0)
  except Exception as exc: print('Ollama modelini boşaltma hatası:',str(exc),flush=True)

def main():
 if '--worker' in sys.argv: worker(); return
 if OUT.exists(): raise FileExistsError('Önceki karşılaştırma korunuyor')
 ensure_memory_safe(); p=subprocess.Popen([sys.executable,'-u','-m','evaluation.minilm_generation','--worker'],cwd=ROOT)
 prev=None; high=0; low=0
 while p.poll() is None:
  try:
   now=memory_snapshot()
   if prev:
    dt=max(now['time']-prev['time'],.001); rate=(max(0,now['swapins']-prev['swapins'])+max(0,now['swapouts']-prev['swapouts']))*now['page_size']/dt
    high=high+1 if rate>=4*1024**2 else 0; low=low+1 if now['free_percent']<20 else 0
    if high>=2 or low>=2: raise RuntimeError(f'Sürekli bellek baskısı: swap {high}, düşük bellek {low}')
   prev=now
  except Exception as exc:
   print('DURDURULDU',exc,flush=True); p.terminate(); p.wait(timeout=10)
   try:
    import ollama
    ollama.Client(host=OLLAMA_HOST).generate(model=LLM_MODEL,keep_alive=0)
   except Exception: pass
   if OUT.exists():
    data=json.loads(OUT.read_text()); data['status']='stopped_memory_pressure'; data['error']=str(exc); save(data)
   break
  time.sleep(2)
 if p.returncode: raise SystemExit(p.returncode)
if __name__=='__main__': main()
