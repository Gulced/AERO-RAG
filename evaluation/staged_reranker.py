"""Ölçümlü BGE denemesi; ebeveyn bellek baskısını izler ve tehlikede işçiyi durdurur."""
import json,os,subprocess,sys,time
from pathlib import Path
from src.config import ROOT
from src.reranker import BGE_RERANKER_MODEL as MODEL_NAME,ensure_memory_safe,memory_snapshot,macos_swap_used,MemorySafetyError

OUTPUT=ROOT/'results/reranker_staged_real.json'
def save(data):
    temp=OUTPUT.with_suffix('.tmp'); temp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8'); os.replace(temp,OUTPUT)
def reading():
    import resource
    import torch
    state={'system':memory_snapshot(),'swap_used_bytes':macos_swap_used(),'python_peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    if torch.backends.mps.is_available():
        state.update(mps_current_allocated_bytes=torch.mps.current_allocated_memory(),mps_driver_allocated_bytes=torch.mps.driver_allocated_memory())
    return state

def worker():
    from huggingface_hub import snapshot_download
    from src.reranker import BGEReranker
    old=json.loads((ROOT/'results/generation_smoke_test.json').read_text())
    item=next(x for x in old if x['mode']=='rag' and x['question']=='Tehlike ve risk arasındaki fark nedir?')
    candidates=item['retrieved_chunks'][:10]; question=item['question']
    result={'status':'running','model':MODEL_NAME,'batch_size':1,'query':question,'candidates_source':'Önceki kayıtlı E5 araması; yeni retrieval ölçümü değildir.','measurements':[],'stages':[]}
    try:
        result['measurements'].append({'phase':'before_download','value':reading()}); save(result)
        print('Model dosyaları indiriliyor...',flush=True); t=time.perf_counter()
        path=Path(snapshot_download(MODEL_NAME,allow_patterns=['config.json','model.safetensors','tokenizer*.json','sentencepiece.bpe.model','special_tokens_map.json']))
        result['download_seconds']=time.perf_counter()-t
        result['downloaded_files']={p.name:p.stat().st_size for p in path.iterdir() if p.is_file()}
        result['downloaded_bytes']=sum(result['downloaded_files'].values())
        result['measurements'].append({'phase':'before_model_load','value':reading()}); save(result)
        print('Model yükleniyor...',flush=True); model=BGEReranker(batch_size=1,local_files_only=True,model_name=MODEL_NAME)
        result['device']=model.device; result['model_load_seconds']=model.load_seconds
        result['parameter_count']=sum(p.numel() for p in model.model.model.parameters())
        result['measurements'].append({'phase':'after_model_load','value':reading()}); save(result)
        for n in (1,3,10):
            print(f'Reranking {n} aday...',flush=True); start=time.perf_counter()
            ranked=model.rerank(question,candidates[:n]); duration=time.perf_counter()-start
            result['stages'].append({'candidate_count':n,'duration_seconds_including_memory_checks':duration,'ranked':ranked})
            result['measurements'].append({'phase':f'after_{n}_candidates','value':reading()}); save(result)
        result['status']='completed'; save(result)
    except Exception as exc:
        result['status']='failed'; result['error']=f'{type(exc).__name__}: {exc}'; save(result); raise

def main():
    if '--worker' in sys.argv: worker(); return
    if OUTPUT.exists(): raise FileExistsError('Mevcut gerçek deney dosyasının üzerine yazılmaz')
    try:
        ensure_memory_safe()
    except MemorySafetyError as exc:
        save({'status':'stopped_memory_pressure','model':MODEL_NAME,'stages':[],'download_started':False,'error':str(exc)})
        raise
    process=subprocess.Popen([sys.executable,'-u','-m','evaluation.staged_reranker','--worker'],cwd=ROOT)
    while process.poll() is None:
        try: ensure_memory_safe()
        except MemorySafetyError as exc:
            print('Bellek güvenliği: işçi durduruluyor:',exc,flush=True)
            process.terminate()
            try: process.wait(timeout=10)
            except subprocess.TimeoutExpired: process.kill(); process.wait()
            try: result=json.loads(OUTPUT.read_text())
            except (FileNotFoundError,json.JSONDecodeError): result={'model':MODEL_NAME,'stages':[]}
            result['status']='stopped_memory_pressure'; result['error']=str(exc); save(result); return
        time.sleep(2)
    if process.returncode: raise SystemExit(process.returncode)
if __name__=='__main__': main()
