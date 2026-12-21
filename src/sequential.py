"""Modelleri ardışık worker süreçlerinde çalıştırır; bellek baskısını izler."""
import json,os,resource,subprocess,sys,threading,time
from .config import ROOT,LLM_MODEL,GENERATION_PARAMETERS,LOW_MEMORY_PARAMETERS
from .reranker import memory_snapshot,ensure_memory_safe,MemorySafetyError
from .prompts import baseline_messages,rag_messages,INSUFFICIENT
from .citations import validate_citations

class WorkerError(RuntimeError): pass

def snapshot():
    result={'system':memory_snapshot(),'parent_peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    try:
        import ollama
        result['ollama_loaded_models']=[x.model for x in ollama.Client().ps().models]
    except Exception as exc: result['ollama_error']=str(exc)
    return result

def run_worker(request,timeout=300):
    ensure_memory_safe(); before=snapshot(); start=time.perf_counter()
    if request['stage'] in ('security','nli','nli_checkpoint','vlm'):
        if 'ollama_error' in before: raise WorkerError('Ollama model durumu doğrulanamadı; güvenlik worker başlatılmadı.')
        if before.get('ollama_loaded_models'): raise WorkerError('Ollama modeli bellekte; güvenlik veya NLI worker başlatılmadı.')
    if request['stage']=='content_guard':
        if 'ollama_error' in before: raise WorkerError('Ollama model durumu doğrulanamadı.')
        if before.get('ollama_loaded_models'): raise WorkerError('Ollama modeli bellekte; Llama Guard başlatılmadı.')
    if request['stage']=='generation':
        if 'ollama_error' in before: raise WorkerError('Ollama model durumu kontrol edilemedi: '+before['ollama_error'])
        others=[m for m in before['ollama_loaded_models'] if m!=request['model']]
        if others: raise WorkerError('Başka Ollama modeli bellekte; eşzamanlı yükleme yapılmadı: '+', '.join(others))
    proc=subprocess.Popen([sys.executable,'-m','src.sequential_worker'],cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    stopped=threading.Event(); reason=[]
    def monitor():
        previous=None; high=low=0
        while not stopped.wait(1):
            try:
                current=memory_snapshot()
                if previous and current:
                    dt=max(current['time']-previous['time'],.001)
                    rate=(max(0,current['swapins']-previous['swapins'])+max(0,current['swapouts']-previous['swapouts']))*current['page_size']/dt
                    high=high+1 if rate>=4*1024**2 else 0; low=low+1 if current['free_percent']<20 else 0
                    if (high>=2 and low>=2) or current['free_percent']<10:
                        reason.append(f'Sürekli bellek baskısı: yüksek swap {high}, düşük bellek {low}'); proc.terminate(); return
                previous=current
            except Exception as exc:
                reason.append('Bellek izlenemedi: '+str(exc)); proc.terminate(); return
    thread=threading.Thread(target=monitor,daemon=True); thread.start()
    try:
        out,err=proc.communicate(json.dumps(request,ensure_ascii=False),timeout=timeout)
    except subprocess.TimeoutExpired:
        proc.terminate()
        try: out,err=proc.communicate(timeout=10)
        except subprocess.TimeoutExpired: proc.kill(); out,err=proc.communicate()
        raise WorkerError(f"{request['stage']} worker zaman aşımına uğradı")
    finally:
        stopped.set(); thread.join(timeout=5)
        if proc.poll() is None: proc.terminate(); proc.wait(timeout=10)
    after=snapshot()
    metrics={'stage':request['stage'],'before':before,'after':after,'elapsed_seconds':time.perf_counter()-start,'worker_exit_code':proc.returncode}
    if before.get('system') and after.get('system'):
        old,new=before['system'],after['system']
        swapout=max(0,new['swapouts']-old['swapouts'])*new['page_size']
        metrics['system_swapout_delta_bytes']=swapout
        metrics['memory_alert']=swapout>=1024**3
    if reason: raise WorkerError(reason[0])
    try: data=json.loads(out)
    except json.JSONDecodeError as exc: raise WorkerError(f"{request['stage']} geçersiz çıktı: {err[-500:]}") from exc
    if proc.returncode or 'error' in data: raise WorkerError(f"{request['stage']} hatası: {data.get('error',err[-500:])}")
    metrics.update({k:data[k] for k in ('worker_seconds','worker_memory_before','worker_memory_after')})
    return data['result'],metrics

class SequentialEngine:
    def __init__(self,model=LLM_MODEL,parameters=None,low_memory=False,security_enabled=False,content_guard_enabled=False,local_security=False):
        if low_memory and (model != LLM_MODEL or parameters is not None): raise ValueError('Düşük bellek modu sabit 3B model ve parametreleri kullanır.')
        self.model=model; self.low_memory=low_memory; self.security_enabled=security_enabled; self.content_guard_enabled=content_guard_enabled; self.local_security=local_security or security_enabled
        self.parameters=dict(LOW_MEMORY_PARAMETERS if low_memory else GENERATION_PARAMETERS if parameters is None else parameters)
    def answer(self,question,mode,oracle_sources=None,fixed_chunks=None,structured=False,progress=None):
        def emit(stage):
            if progress: progress(stage)
        if not question.strip(): raise ValueError('Soru boş olamaz')
        if mode not in ('baseline','rag','reranked_rag','oracle'): raise ValueError('Geçersiz mod')
        if self.low_memory:
            # Fail before loading even the retriever until exact context protection exists.
            from .llm import OllamaLLM
            OllamaLLM(model=self.model,parameters=self.parameters,strict_context=True).estimate_context(baseline_messages(question))
        start=time.perf_counter(); metrics=[]; retrieved=[]; selected=[]; security=[]
        def security_scan(items, kind):
            from .security.schemas import SecurityStop
            from .security.firewall_adapter import scan_local
            for value in items:
                checked=scan_local(value['text'],kind if kind=='question' else 'source')
                checked['phase']=kind; checked['source_id']=value.get('source_id')
                security.append(checked)
                if checked.get('decision')!='ALLOW': raise SecurityStop(checked)
            if not self.security_enabled: return
            try:
                result,measure=run_worker({'stage':'security','items':items})
                if measure.get('memory_alert'): raise RuntimeError('Güvenlik taramasında yüksek swap-out')
            except Exception as exc:
                raise SecurityStop({'decision':'UNAVAILABLE','reason':'Tarama gerçekleştirilemedi: '+str(exc),'phase':kind}) from exc
            for item in result.get('items',[]):
                item['phase']=kind; item['elapsed_seconds']=result.get('elapsed_seconds')
                security.append(item)
                checked=scan_local({'decision':item.get('decision'),'malicious_score':item.get('malicious_score')},'model_result')
                checked['phase']=kind;checked['source_id']=item.get('source_id');security.append(checked)
                if checked.get('decision') != item.get('decision'):
                    raise SecurityStop({'decision':'ERROR','reason':'Model ve framework kararı uyuşmuyor','phase':kind})
                if checked.get('decision')!='ALLOW':
                    item['decision']=checked.get('decision','ERROR')
                    raise SecurityStop(item)
            if len(result.get('items',[]))!=len(items): raise SecurityStop({'decision':'ERROR','reason':'Eksik tarama','phase':kind})
        if self.local_security: security_scan([{'text':question}],'question')
        def content_check(answer=None):
            from .security.schemas import SecurityStop
            from .security.content_safety import enforce
            phase='guard_output' if answer is not None else 'guard_input'
            try:
                result,measure=run_worker({'stage':'content_guard','question':question,'answer':answer})
                if measure.get('memory_alert'): raise RuntimeError('Bellek koruması uyarısı')
                if 'ollama_error' in measure.get('after',{}): raise RuntimeError('Ollama bellek durumu doğrulanamadı')
                if measure.get('after',{}).get('ollama_loaded_models'): raise RuntimeError('Güvenlik modeli bellekten boşaltılmadı')
            except Exception as exc:
                raise SecurityStop({'decision':'UNAVAILABLE','phase':phase,'reason':str(exc)}) from exc
            result['phase']=phase;security.append(result);enforce(result,phase)
        if self.content_guard_enabled: content_check()
        if mode in ('rag','reranked_rag') and fixed_chunks is not None:
            selected=[dict(x,source_id=f'S{i+1}') for i,x in enumerate(fixed_chunks[:3])]
        elif mode in ('rag','reranked_rag'):
            emit('retrieval_started')
            retrieved,m=run_worker({'stage':'retrieval','question':question,'low_memory':self.low_memory}); metrics.append(m)
            emit('retrieval_completed')
            if m.get('memory_alert'): raise WorkerError('Retrieval aşamasında sistem genelinde yüksek swap-out; sonraki aşama durduruldu.')
            ordered=retrieved
            if mode=='reranked_rag':
                emit('reranking_started')
                ordered,m=run_worker({'stage':'reranking','question':question,'candidates':retrieved}); metrics.append(m)
                emit('reranking_completed')
                if m.get('memory_alert'): raise WorkerError('Reranking aşamasında sistem genelinde yüksek swap-out; sonraki aşama durduruldu.')
            selected=[dict(x,source_id=f'S{i+1}') for i,x in enumerate(ordered[:3])]
        elif mode=='oracle':
            if not oracle_sources: raise ValueError('Oracle kaynakları yok')
            selected=[dict(x,source_id=f'S{i+1}') for i,x in enumerate(oracle_sources[:3])]
        if mode!='baseline' and not selected:
            result={'question':question,'mode':mode,'answer':INSUFFICIENT,'model':self.model,'selected_chunks':[],'retrieved_chunks':retrieved,'citations':[],'invalid_citations':[],'citation_validation_status':'no_retrieval_results','generation_parameters':dict(self.parameters),'metrics':metrics,'total_latency_ms':(time.perf_counter()-start)*1000,'structured':structured}
            if structured:
                result['validation']={'json_valid':None,'schema_valid':None,'data':None,'errors':['Kaynak bulunmadı; model çağrılmadı, JSON üretilmedi.'],'missing_source_claims':[],'invalid_source_ids':[],'citations':[],'citation_validation_status':'no_retrieval_results'}
            return result
        if self.local_security and selected:
            security_scan([{'text':c['text'],'source_id':c['source_id']} for c in selected],'sources')
        if structured:
            from .structured import messages_for,StructuredBaseline,StructuredRAG
            structured_mode='baseline' if mode=='baseline' else 'rag'
            messages=messages_for(question,structured_mode,selected,'improved')
            schema=(StructuredBaseline if structured_mode=='baseline' else StructuredRAG).model_json_schema()
        else:
            messages=baseline_messages(question) if mode=='baseline' else rag_messages(question,selected)
            schema=None
        if self.low_memory:
            from .llm import OllamaLLM
            OllamaLLM(model=self.model,parameters=self.parameters,strict_context=True).estimate_context(messages)
        try:
            emit('generation_started')
            response,m=run_worker({'stage':'generation','messages':messages,'model':self.model,'parameters':self.parameters,'output_schema':schema,'low_memory':self.low_memory}); metrics.append(m)
            emit('generation_completed')
        except BaseException:
            try:
                import ollama
                client=ollama.Client(timeout=15)
                if any(x.model == self.model for x in client.ps().models):
                    client.generate(model=self.model,keep_alive=0)
            except Exception: pass
            raise
        if self.content_guard_enabled: content_check(response['answer'])
        validation=None
        if mode!='baseline': emit('citation_validation_started')
        if structured:
            from .structured import validate_output
            validation=validate_output(response['answer'],structured_mode,selected)
            cites,invalid,status=validation['citations'],validation['invalid_source_ids'],validation['citation_validation_status']
        else:
            cites,invalid,status=([],[],'not_applicable') if mode=='baseline' else validate_citations(response['answer'],selected)
        return {'security_enabled':self.security_enabled,'security_results':security,'question':question,'mode':mode,'model':self.model,'answer':response['answer'],'structured':structured,'validation':validation,'retrieved_chunks':retrieved,'selected_chunks':selected,'citations':cites,'invalid_citations':invalid,'citation_validation_status':status,'generation_parameters':dict(self.parameters),'generation_latency_ms':response['latency_ms'],'prompt_eval_count':response['prompt_eval_count'],'eval_count':response['eval_count'],'done_reason':response['done_reason'],'load_duration_ns':response.get('load_duration_ns'),'eval_duration_ns':response.get('eval_duration_ns'),'ollama_loaded_samples':response.get('ollama_loaded_samples',[]),'context_estimate':response['context_estimate'],'total_latency_ms':(time.perf_counter()-start)*1000,'metrics':metrics,'memory_alert':any(m.get('memory_alert',False) for m in metrics),'notice':'Bağlam kaynakları, model atıflarıyla aynı değildir; kimlik eşleşmesi anlamsal doğruluk garantisi değildir.' if mode!='baseline' else 'Doküman destekli değildir.'}
