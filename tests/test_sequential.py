import json,subprocess
import pytest
import src.sequential as seq
from evaluation import sequential_experiment as exp


def hit(i): return {'chunk_id':f'id{i}','document_title':'FAA','pdf_page':i,'printed_page':f'3-{i}','source_url':'https://example.org','text':f'text {i}','similarity':0.5,'metadata':{'key':i}}

def test_order_metadata_and_citation(monkeypatch):
    events=[]; candidates=[hit(1),hit(2)]
    def run(req):
        events.append(req['stage'])
        if req['stage']=='retrieval': return candidates,{'stage':'retrieval'}
        if req['stage']=='reranking':
            assert req['candidates']==candidates
            return [dict(candidates[1],original_rank=2,reranked_rank=1),dict(candidates[0],original_rank=1,reranked_rank=2)],{'stage':'reranking'}
        assert 'text 2' in req['messages'][1]['content']
        return {'answer':'Metin [S1]','latency_ms':3,'prompt_eval_count':5,'eval_count':2,'done_reason':'stop','context_estimate':{}},{'stage':'generation'}
    monkeypatch.setattr(seq,'run_worker',run)
    result=seq.SequentialEngine().answer('soru','reranked_rag')
    assert events==['retrieval','reranking','generation']
    assert result['selected_chunks'][0]['metadata']=={'key':2} and result['citations'][0]['pdf_page']==2
    assert result['citation_validation_status']=='valid_ids_only'

def test_baseline_and_oracle_skip_retrieval(monkeypatch):
    events=[]
    def run(req):
        events.append(req['stage']); return {'answer':'yanıt','latency_ms':0,'prompt_eval_count':1,'eval_count':1,'done_reason':'stop','context_estimate':{}},{'stage':'generation'}
    monkeypatch.setattr(seq,'run_worker',run)
    assert seq.SequentialEngine().answer('soru','baseline')['citations']==[]
    r=seq.SequentialEngine().answer('soru','oracle',[hit(1)])
    assert events==['generation','generation'] and r['selected_chunks'][0]['pdf_page']==1

def test_model_selection_and_fixed_context(monkeypatch):
    seen=[]
    def run(req):
        seen.append(req)
        return {'answer':'yanıt [S1]','latency_ms':0,'prompt_eval_count':1,'eval_count':1,'done_reason':'stop','context_estimate':{}},{'stage':'generation'}
    monkeypatch.setattr(seq,'run_worker',run)
    result=seq.SequentialEngine(model='custom:8b').answer('soru','reranked_rag',fixed_chunks=[hit(3)])
    assert result['model']=='custom:8b' and seen[0]['model']=='custom:8b'
    assert [x['stage'] for x in seen]==['generation'] and result['selected_chunks'][0]['pdf_page']==3

def test_other_model_is_not_unloaded_or_loaded_simultaneously(monkeypatch):
    monkeypatch.setattr(seq,'ensure_memory_safe',lambda:None)
    monkeypatch.setattr(seq,'snapshot',lambda:{'ollama_loaded_models':['other:model']})
    with pytest.raises(seq.WorkerError,match='Başka Ollama modeli'):
        seq.run_worker({'stage':'generation','model':'new:model'})

def test_worker_failure(monkeypatch):
    monkeypatch.setattr(seq,'ensure_memory_safe',lambda:None); monkeypatch.setattr(seq,'snapshot',lambda:{})
    class Process:
        returncode=1
        def __init__(self,*a,**kw): pass
        def communicate(self,*a,**kw): return ('{"error":"hata"}','')
        def poll(self): return 1
    monkeypatch.setattr(seq.subprocess,'Popen',Process)
    with pytest.raises(seq.WorkerError,match='hata'): seq.run_worker({'stage':'retrieval'})

def test_worker_timeout_terminates(monkeypatch):
    monkeypatch.setattr(seq,'ensure_memory_safe',lambda:None); monkeypatch.setattr(seq,'snapshot',lambda:{})
    class Process:
        instance=None; returncode=None
        def __init__(self,*a,**kw): Process.instance=self; self.terminated=False
        def communicate(self,*a,**kw):
            if not self.terminated: raise subprocess.TimeoutExpired('worker',1)
            return ('','')
        def terminate(self): self.terminated=True; self.returncode=-15
        def poll(self): return self.returncode
    monkeypatch.setattr(seq.subprocess,'Popen',Process)
    with pytest.raises(seq.WorkerError,match='zaman aşımı'): seq.run_worker({'stage':'retrieval'},timeout=1)
    assert Process.instance.terminated

def test_checkpoint_resume_and_failure(tmp_path,monkeypatch):
    dest=tmp_path/'results.json'; monkeypatch.setattr(exp,'MEM',tmp_path/'memory.json')
    class Engine:
        count=0
        def answer(self,*a,**kw): self.count+=1; return {'metrics':[],'answer':'ok'}
    engine=Engine()
    assert exp.run_one(engine,dest,'soru','baseline')
    assert exp.run_one(engine,dest,'soru','baseline') and engine.count==1
    assert len(json.loads(dest.read_text())['attempts'])==1
    class Fail:
        def answer(self,*a,**kw): raise RuntimeError('failure')
    assert not exp.run_one(Fail(),dest,'başka','rag')
    assert json.loads(dest.read_text())['attempts'][-1]['status']=='failed'
