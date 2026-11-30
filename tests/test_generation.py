from types import SimpleNamespace
import httpx
import pytest
from src.citations import validate_citations
from src.llm import OllamaLLM, OllamaConnectionError, ContextLimitError
from src.prompts import INSUFFICIENT
from src.rag import AnswerEngine

class FakeLLM:
    model='test-model'
    parameters={'temperature':0,'seed':42,'num_ctx':4096,'num_predict':512,'top_p':0.9}
    def __init__(self,answer='Yanıt [S1] ve [S99].'): self.messages=[]; self.response=answer
    def generate(self,messages):
        self.messages.append(messages)
        return {'answer':self.response,'latency_ms':2.0,'prompt_eval_count':10,'eval_count':5,'context_estimate':{'exact':False}}

class FakeRetriever:
    def __init__(self,hits): self.hits=hits; self.calls=[]
    def search(self,question,top_k): self.calls.append((question,top_k)); return self.hits

def hit(i):
    return {'text':f'Kaynak metni {i}', 'document_title':f'Belge {i}','pdf_page':i+10,'printed_page':f'2-{i}',
            'chunk_id':f'chunk-{i}','source_url':'https://example.org','distance':0.1,'similarity':0.9,'metadata':{}}

def test_baseline_no_retrieval_and_result():
    llm=FakeLLM('Normal cevap')
    def forbidden(): raise AssertionError('Retrieval kullanılmamalı')
    result=AnswerEngine(llm=llm,retriever_factory=forbidden).answer('Soru?','baseline')
    assert result.retrieved_chunks==result.selected_chunks==result.citations==result.invalid_citations==[]
    assert result.citation_validation_status=='not_applicable' and result.notice and result.mode=='baseline'
    assert result.question=='Soru?' and result.prompt_eval_count==10 and result.eval_count==5
    assert result.retrieval_latency_ms==0 and result.generation_latency_ms>=0 and result.total_latency_ms>=0
    assert 'Kaynak metni' not in str(llm.messages)

def test_rag_selection_citation_metadata_and_invalid():
    llm=FakeLLM(); retriever=FakeRetriever([hit(i) for i in range(1,6)])
    r=AnswerEngine(llm=llm,retriever=retriever).answer('Soru?', 'rag')
    assert retriever.calls==[('Soru?',10)] and len(r.retrieved_chunks)==5 and len(r.selected_chunks)==3
    content=llm.messages[0][1]['content']
    assert all(f'Kaynak metni {i}' in content for i in range(1,4)) and 'Kaynak metni 4' not in content
    assert 'güvenilmeyen' in llm.messages[0][0]['content']
    assert r.citations[0]['pdf_page']==11 and r.citations[0]['printed_page']=='2-1' and r.citations[0]['chunk_id']=='chunk-1'
    assert r.invalid_citations==['S99'] and r.citation_validation_status=='invalid_ids'
    assert r.total_latency_ms>=r.retrieval_latency_ms>=0 and r.generation_latency_ms>=0

def test_citations_valid_no_citations_and_empty_retrieval():
    source=dict(hit(1),source_id='S1')
    good,bad,status=validate_citations('Doğru [S1].',[source])
    assert status=='valid_ids_only' and good[0]['document_title']=='Belge 1' and not bad
    assert validate_citations('Karma [S1, S99]',[source])[1]==['S99']
    assert validate_citations('Kanıtsız.',[source])[2]=='no_citations'
    llm=FakeLLM(); r=AnswerEngine(llm=llm,retriever=FakeRetriever([])).answer('Soru','rag')
    assert r.answer==INSUFFICIENT and r.citation_validation_status=='no_retrieval_results' and not llm.messages

def test_connection_error_and_context_limit():
    class Broken:
        def chat(self,**kwargs): raise httpx.ConnectError('offline')
    llm=OllamaLLM(client=Broken())
    with pytest.raises(OllamaConnectionError,match='bağlanılamadı'): llm.generate([{'role':'user','content':'Merhaba'}])
    with pytest.raises(ContextLimitError): llm.generate([{'role':'user','content':'a'*20000}])

def test_ollama_options_and_counts():
    class Client:
        def chat(self,**kwargs):
            assert kwargs['options']=={'temperature':0,'seed':42,'num_ctx':4096,'num_predict':512,'top_p':0.9}
            return SimpleNamespace(message=SimpleNamespace(content='yanıt'),prompt_eval_count=42,eval_count=8)
    out=OllamaLLM(client=Client()).generate([{'role':'system','content':'sistem'},{'role':'user','content':'soru'}])
    assert out['answer']=='yanıt' and out['prompt_eval_count']==42 and out['eval_count']==8 and not out['context_estimate']['exact']
