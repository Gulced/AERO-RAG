import json
from types import SimpleNamespace
import pytest
import src.sequential as seq
from src.llm import OllamaLLM,OllamaConnectionError
from evaluation.llama_comparison import identity,context_for


def test_same_checkpoint_model_specific():
 a=identity('soru','rag','llama3.2:3b');b=identity('soru','rag','llama3.1:8b-instruct-q4_K_M')
 assert a!=b and a==identity('soru','rag','llama3.2:3b')
 from evaluation.llama_structured_comparison import identity as structured_identity
 assert structured_identity('soru','rag','llama3.2:3b')!=a

def test_fixed_context_matches_previous():
 q='Tehlike ve risk arasındaki fark nedir?'
 assert context_for(q,'rag')[1]['pdf_page']==17
 assert context_for(q,'reranked_rag')[0]['pdf_page']==17
 assert context_for(q,'oracle')[0]['pdf_page']==17

def test_ollama_error_is_clear():
 import ollama
 class Client:
  def chat(self,**kw): raise ollama.ResponseError('model bulunamadı',status_code=404)
 with pytest.raises(OllamaConnectionError,match='başarısız'):
  OllamaLLM(model='missing',client=Client()).generate([{'role':'user','content':'x'}])

def test_context_safety():
 llm=OllamaLLM(client=SimpleNamespace())
 with pytest.raises(ValueError):llm.estimate_context([{'role':'user','content':'x'*30000}])

def test_sequential_structured_schema_and_sources(monkeypatch):
 calls=[]
 def run(req):
  calls.append(req)
  answer=json.dumps({'answer_status':'answered','claims':[{'text':'Açıklama','source_ids':['S1']}],'limitations':[]})
  return {'answer':answer,'latency_ms':1,'prompt_eval_count':10,'eval_count':4,'done_reason':'stop','context_estimate':{}},{'stage':'generation'}
 monkeypatch.setattr(seq,'run_worker',run)
 source={'text':'içerik','chunk_id':'x','document_title':'FAA','pdf_page':17,'printed_page':'3-3','source_url':'https://example.org'}
 r=seq.SequentialEngine(model='8b-test').answer('soru','rag',fixed_chunks=[source],structured=True)
 assert calls[0]['model']=='8b-test' and calls[0]['output_schema']['properties']['claims']
 assert r['validation']['schema_valid'] and r['citations'][0]['pdf_page']==17

def test_sequential_structured_invalid_id(monkeypatch):
 def run(req):
  answer=json.dumps({'answer_status':'answered','claims':[{'text':'Açıklama','source_ids':['S99']}],'limitations':[]})
  return {'answer':answer,'latency_ms':1,'prompt_eval_count':10,'eval_count':4,'done_reason':'stop','context_estimate':{}},{'stage':'generation'}
 monkeypatch.setattr(seq,'run_worker',run)
 source={'text':'içerik','chunk_id':'x','document_title':'FAA','pdf_page':17,'printed_page':'3-3','source_url':'https://example.org'}
 r=seq.SequentialEngine().answer('soru','rag',fixed_chunks=[source],structured=True)
 assert r['invalid_citations']==['S99'] and not r['citations']

def test_large_stage_swapout_is_flagged(monkeypatch):
 monkeypatch.setattr(seq,'ensure_memory_safe',lambda:None)
 states=iter([{'system':{'swapouts':0,'page_size':16384},'ollama_loaded_models':[]},
              {'system':{'swapouts':70000,'page_size':16384},'ollama_loaded_models':[]}])
 monkeypatch.setattr(seq,'snapshot',lambda:next(states))
 class Process:
  returncode=0
  def __init__(self,*a,**kw): pass
  def communicate(self,*a,**kw):
   return (json.dumps({'result':'ok','worker_seconds':1,'worker_memory_before':{},'worker_memory_after':{}}),'')
  def poll(self): return 0
 monkeypatch.setattr(seq.subprocess,'Popen',Process)
 result,metrics=seq.run_worker({'stage':'generation','model':'x'})
 assert result=='ok' and metrics['memory_alert'] and metrics['system_swapout_delta_bytes']>=1024**3

def test_seq_baseline_schema_does_not_request_source_ids(monkeypatch):
 calls=[]
 def run(req):
  calls.append(req)
  answer=json.dumps({'answer_status':'answered','claims':[{'text':'Yanıt'}],'limitations':[]})
  return {'answer':answer,'latency_ms':1,'prompt_eval_count':5,'eval_count':4,'done_reason':'stop','context_estimate':{}},{'stage':'generation'}
 monkeypatch.setattr(seq,'run_worker',run)
 result=seq.SequentialEngine(model='test:3b').answer('soru','baseline',structured=True)
 assert result['validation']['schema_valid'] and result['citation_validation_status']=='not_applicable'
 assert 'source_ids' not in str(calls[0]['output_schema'])

def test_stage_memory_alert_stops_before_next_model(monkeypatch):
 calls=[]
 def run(req):
  calls.append(req['stage'])
  return ([{'text':'x'}],{'stage':'retrieval','memory_alert':True})
 monkeypatch.setattr(seq,'run_worker',run)
 with pytest.raises(seq.WorkerError,match='swap-out'):
  seq.SequentialEngine().answer('soru','reranked_rag')
 assert calls==['retrieval']

def test_cli_passes_model_and_structured(monkeypatch,capsys):
 import sys
 from src import cli
 calls=[]
 class FakeEngine:
  def __init__(self,model): calls.append(('model',model))
  def answer(self,question,mode,structured=False):
   calls.append((question,mode,structured)); return {'mode':mode}
 monkeypatch.setattr(seq,'SequentialEngine',FakeEngine)
 monkeypatch.setattr(sys,'argv',['cli','--sequential','--structured','--model','custom:8b','--mode','rag','--question','SMS?'])
 assert cli.main()==0 and calls==[('model','custom:8b'),('SMS?','rag',True)]
 assert json.loads(capsys.readouterr().out)['mode']=='rag'
