"""Aynı kaydedilmiş adaylarla süreç başına tek model; ebeveyn basıncı izler."""
import json,os,subprocess,sys,time,resource
from pathlib import Path
from src.config import ROOT,RERANKER_MODEL
from src.reranker import memory_snapshot,ensure_memory_safe,macos_swap_used,MemorySafetyError

OUT=ROOT/'results/minilm_reranker_test.json'
PERF=ROOT/'results/minilm_memory_performance.json'

def atomic(path,value):
    tmp=path.with_suffix(path.suffix+'.tmp'); tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n'); os.replace(tmp,path)
def snapshot():
    import torch
    value={'system':memory_snapshot(),'swap_used_bytes':macos_swap_used(),'python_peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    if torch.backends.mps.is_available():
        value.update(mps_tensor_bytes=torch.mps.current_allocated_memory(),mps_driver_bytes=torch.mps.driver_allocated_memory())
    return value

def worker(device):
    import torch
    from src.reranker import BGEReranker
    from huggingface_hub import snapshot_download
    old=json.loads((ROOT/'results/generation_smoke_test.json').read_text())
    examples=[x for x in old if x['mode']=='rag']
    target=next(x for x in examples if x['question']=='Tehlike ve risk arasındaki fark nedir?')
    payload=json.loads(OUT.read_text()); run={'device_requested':device,'status':'running','batch_size':1,'stages':[],'queries':[],'memory':[]}
    payload['runs'].append(run); atomic(OUT,payload)
    def update(): atomic(OUT,payload)
    try:
        run['memory'].append({'stage':'before_load','measurement':snapshot()}); update()
        started=time.perf_counter(); reranker=BGEReranker(device=device,batch_size=1,memory_check=lambda:None,local_files_only=True)
        run['load_seconds']=time.perf_counter()-started; run['device_actual']=reranker.device
        run['parameter_count']=sum(p.numel() for p in reranker.model.model.parameters())
        path=Path(snapshot_download(RERANKER_MODEL,local_files_only=True,allow_patterns=['config.json','model.safetensors','tokenizer*.json','sentencepiece.bpe.model','special_tokens_map.json'])); run['snapshot_files']={p.name:p.stat().st_size for p in path.iterdir() if p.is_file()}
        run['memory'].append({'stage':'after_load','measurement':snapshot()}); update()
        for n in (1,3,10):
            print(f'{device}: {n} aday',flush=True); t=time.perf_counter(); result=reranker.rerank(target['question'],target['retrieved_chunks'][:n]); elapsed=time.perf_counter()-t
            run['stages'].append({'candidate_count':n,'seconds':elapsed,'results':result}); run['memory'].append({'stage':f'after_{n}','measurement':snapshot()}); update()
        for entry in examples:
            print(f"{device}: {entry['question']}",flush=True); t=time.perf_counter(); candidates=entry['retrieved_chunks']; results=reranker.rerank(entry['question'],candidates)
            run['queries'].append({'question':entry['question'],'original_candidates':candidates,'reranked':results,'reranking_seconds':time.perf_counter()-t,'original_retrieval_latency_ms_from_prior_experiment':entry['retrieval_latency_ms']}); update()
        run['memory'].append({'stage':'after_all_queries','measurement':snapshot()}); run['status']='completed'; update()
    except Exception as exc:
        run['status']='failed'; run['error']=f'{type(exc).__name__}: {exc}'; update(); raise

def supervise(device):
    if device=='cpu':
        if OUT.exists() != PERF.exists(): raise FileExistsError('Eksik deney dosyası; otomatik devam edilmez')
        if OUT.exists():
            if any(x['status']=='completed' and x['device_requested']=='cpu' for x in json.loads(OUT.read_text())['runs']):
                raise FileExistsError('Tamamlanmış CPU deneyi korunuyor')
        else:
            sample=json.loads(Path('/private/tmp/aero_memory_sample.json').read_text())
            atomic(OUT,{'model':RERANKER_MODEL,'candidate_source':'Önceki deneyde kaydedilen E5 ilk 10 aday; her iki sıralama aynı adayları kullanır.','runs':[]})
            atomic(PERF,{'baseline_samples':sample,'monitor_samples':[],'status':'running'})
    ensure_memory_safe()
    process=subprocess.Popen([sys.executable,'-u','-m','evaluation.minilm_experiment','--worker',device],cwd=ROOT)
    samples=[]; previous=None; high=0; low=0
    while process.poll() is None:
        try:
            current=memory_snapshot(); samples.append(current)
            if previous:
                dt=max(current['time']-previous['time'],.001)
                rate=(max(0,current['swapins']-previous['swapins'])+max(0,current['swapouts']-previous['swapouts']))*current['page_size']/dt
                high=high+1 if rate>=4*1024**2 else 0
                low=low+1 if current['free_percent']<20 else 0
                if high>=2 or low>=2: raise MemorySafetyError(f'Sürekli bellek baskısı: yüksek swap {high}, düşük gösterge {low}')
            previous=current
        except MemorySafetyError as e:
            process.terminate(); process.wait(timeout=10)
            data=json.loads(OUT.read_text()); data['runs'][-1].update(status='stopped_memory_pressure',error=str(e)); atomic(OUT,data); print('DURDURULDU:',e,flush=True); break
        time.sleep(2)
    perf=json.loads(PERF.read_text()); perf['monitor_samples'].append({'device':device,'samples':samples,'worker_returncode':process.returncode}); perf['status']='measured'; atomic(PERF,perf)
    if process.returncode: raise SystemExit(process.returncode)

if __name__=='__main__':
    if '--worker' in sys.argv: worker(sys.argv[-1])
    else: supervise(sys.argv[-1])
