from pathlib import Path
from types import SimpleNamespace
import sys
import pytest
from streamlit.testing.v1 import AppTest
import src.sequential as seq
import src.sequential_worker as worker
from src.config import LOW_MEMORY_PARAMETERS,GENERATION_PARAMETERS
from src.llm import OllamaLLM,ContextLimitError
import ui.assistant as assistant


def test_configuration_and_normal_unchanged():
    low=seq.SequentialEngine(low_memory=True)
    assert low.model=='llama3.2:3b' and low.parameters['num_ctx']==2048 and low.parameters['num_predict']==256
    assert seq.SequentialEngine().parameters==GENERATION_PARAMETERS
    with pytest.raises(ValueError): seq.SequentialEngine(model='llama3.1:8b',low_memory=True)
    with pytest.raises(ValueError): seq.SequentialEngine(low_memory=True,parameters=GENERATION_PARAMETERS)


def test_low_context_fails_closed_without_verified_tokenizer():
    llm=OllamaLLM(parameters=LOW_MEMORY_PARAMETERS,client=object(),strict_context=True)
    with pytest.raises(ContextLimitError,match='kesin Llama token'):
        llm.generate([{'role':'user','content':'kısa soru'}])
    with pytest.raises(ContextLimitError,match='Kaynak metinleri kesilmedi'):
        llm.generate([{'role':'user','content':'kaynak'*4000}])


def test_low_retrieval_worker_is_cpu_batch_one(monkeypatch):
    seen={}
    class FakeEmbedder:
        def __init__(self,**kwargs): seen['embedder']=kwargs
    class FakeRetriever:
        def __init__(self,embedder=None): seen['retriever']=embedder
        def search(self,question,top_k): return [question,top_k]
    monkeypatch.setitem(sys.modules,'src.embeddings',SimpleNamespace(Embedder=FakeEmbedder))
    monkeypatch.setitem(sys.modules,'src.retriever',SimpleNamespace(Retriever=FakeRetriever))
    monkeypatch.setattr(worker,'worker_memory',lambda:{})
    out=worker.execute({'stage':'retrieval','low_memory':True,'question':'soru'})
    assert seen['embedder']=={'device':'cpu','batch_size':1} and out['result']==['soru',10]


def test_low_mode_stops_before_generation_worker(monkeypatch):
    stages=[]
    def fake_worker(req):
        stages.append(req)
        return [{'text':'tam kaynak','document_title':'FAA','pdf_page':1,'printed_page':'1','chunk_id':'x','source_url':'x'}],{}
    monkeypatch.setattr(seq,'run_worker',fake_worker)
    with pytest.raises(ContextLimitError,match='üretim başlatılmadı'):
        seq.SequentialEngine(low_memory=True).answer('soru','rag')
    assert stages==[]  # No model-bearing worker is started before context safety is verified.


def test_ui_low_mode_passed_to_engine(monkeypatch):
    calls=[]
    class Fake:
        def __init__(self,**kwargs): calls.append(kwargs)
        def answer(self,*args,**kwargs): return {'mode':'baseline','answer':'Sahte test sonucu'}
    monkeypatch.setattr(assistant,'SequentialEngine',Fake)
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'),default_timeout=15);app.session_state['assistant_view']='Karşılaştırmalı Deney';app.run()
    app.sidebar.radio[0].set_value('Yapay Zekâ Asistanı').run()
    checkbox=next(x for x in app.checkbox if x.label=='Düşük Bellek Modu')
    checkbox.check();app.text_area[0].set_value('Test');app.button[0].click().run()
    assert not app.exception and calls==[{'model':'llama3.2:3b','local_security':True,'low_memory':True}]


def test_reranking_worker_cpu_batch_one(monkeypatch):
    seen={}
    class FakeReranker:
        def __init__(self,**kwargs): seen.update(kwargs)
        def rerank(self,question,candidates): return candidates
    monkeypatch.setitem(sys.modules,'src.reranker',SimpleNamespace(BGEReranker=FakeReranker))
    monkeypatch.setattr(worker,'worker_memory',lambda:{})
    worker.execute({'stage':'reranking','question':'soru','candidates':[]})
    assert seen['device']=='cpu' and seen['batch_size']==1 and seen['local_files_only']


def test_generation_worker_sets_keep_alive_zero(monkeypatch):
    seen={}
    class FakeLLM:
        def __init__(self,**kwargs): seen.update(kwargs)
        def generate(self,messages,output_schema=None): return {'answer':'mock'}
    import src.llm
    monkeypatch.setattr(src.llm,'OllamaLLM',FakeLLM)
    result=worker.execute({'stage':'generation','model':'llama3.2:3b','parameters':LOW_MEMORY_PARAMETERS,'messages':[],'low_memory':True})
    assert seen['keep_alive']==0 and seen['strict_context'] is True
    assert result['result']['answer']=='mock'
