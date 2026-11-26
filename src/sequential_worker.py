"""Kısa ömürlü tek iş yapan worker; JSON stdin/stdout ile veri aktarır."""
import json,resource,sys,time

def worker_memory():
    value={'rss_peak_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    try:
        import torch
        if torch.backends.mps.is_available():
            value.update(mps_tensor_bytes=torch.mps.current_allocated_memory(),mps_driver_bytes=torch.mps.driver_allocated_memory())
    except Exception as exc: value['mps_error']=str(exc)
    return value

def execute(request):
    kind=request['stage']; start=time.perf_counter(); before=worker_memory() if kind not in ('generation','content_guard') else {'rss_peak_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'mps':'not loaded'}
    if kind=='vlm':
        from .multimodal.worker import execute as vlm_execute
        result=vlm_execute(request)
    elif kind=='nli_checkpoint':
        from .verification.nli_verifier import scan
        from .verification.checkpoint import load_or_create,save
        from .reranker import memory_snapshot
        checkpoint=load_or_create(request['checkpoint_path'],request['identity'])
        def save_item(row,performance):
            if row['id'] in checkpoint['results']: raise ValueError('Tamamlanan örnek tekrar çalıştırılamaz.')
            checkpoint['results'][row['id']]={'prediction':row,'performance':performance,'system':memory_snapshot()}
            checkpoint['status']='in_progress';save(request['checkpoint_path'],checkpoint)
        result=scan(request['items'],on_item=save_item)
    elif kind=='nli':
        from .verification.nli_verifier import scan
        result=scan(request['items'])
    elif kind=='content_guard':
        from .security.llama_guard import classify
        result=classify(request['question'],request.get('answer'))
    elif kind=='security':
        from .security.worker import execute as security_execute
        result=security_execute(request)
    elif kind=='retrieval':
        from .retriever import Retriever
        if request.get('low_memory'):
            from .embeddings import Embedder
            result=Retriever(embedder=Embedder(device='cpu',batch_size=1)).search(request['question'],top_k=10)
        else:
            from .embeddings import Embedder
            result=Retriever(embedder=Embedder(batch_size=1)).search(request['question'],top_k=10)
    elif kind=='reranking':
        from .reranker import BGEReranker
        # The parent continuously watches memory and terminates this worker on sustained pressure.
        result=BGEReranker(batch_size=1,device='cpu',local_files_only=True,memory_check=lambda:None).rerank(request['question'],request['candidates'])
    elif kind=='generation':
        import threading
        import ollama
        from .llm import OllamaLLM
        samples=[]; stop=threading.Event()
        def monitor_model():
            client=ollama.Client()
            while not stop.wait(.15):
                try:
                    for m in client.ps().models:
                        if m.model==request['model']:
                            samples.append(m.model_dump(mode='json'))
                except Exception: pass
        thread=threading.Thread(target=monitor_model,daemon=True);thread.start()
        try: result=OllamaLLM(model=request['model'],parameters=request.get('parameters'),keep_alive=0,strict_context=request.get('low_memory',False)).generate(request['messages'],output_schema=request.get('output_schema'))
        finally: stop.set();thread.join(timeout=3)
        result['ollama_loaded_samples']=samples
    else: raise ValueError('Bilinmeyen worker aşaması')
    after=worker_memory() if kind not in ('generation','content_guard') else {'rss_peak_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'mps':'Ollama ayrı süreçte'}
    return {'result':result,'worker_seconds':time.perf_counter()-start,'worker_memory_before':before,'worker_memory_after':after}

if __name__=='__main__':
    try:
        request=json.load(sys.stdin); print(json.dumps(execute(request),ensure_ascii=False),flush=True)
    except Exception as exc:
        print(json.dumps({'error':f'{type(exc).__name__}: {exc}'},ensure_ascii=False),flush=True); sys.exit(1)
