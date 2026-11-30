from types import SimpleNamespace
import numpy as np
import pytest
from src.reranker import BGEReranker,MemorySafetyError,RerankerLoadError
from src.ranked_retriever import RankedRetriever
from src.rag import AnswerEngine
from evaluation.evaluate_retrieval import evaluate_ranking


def hit(i):
    return {'text':f'text {i}','chunk_id':f'id{i}','document_title':f'Doc {i}','pdf_page':i,'printed_page':f'2-{i}',
            'similarity':0.9-i*0.1,'distance':0.1*i,'metadata':{'custom':i},'source_url':'https://example.org'}
class Model:
    def __init__(self,scores): self.scores=scores; self.to_calls=[]; self.offset=0
    def predict(self,pairs,**kwargs):
        result=self.scores[self.offset:self.offset+len(pairs)]; self.offset+=len(pairs)
        return np.array(result)
    def to(self,device): self.to_calls.append(device)

def create(model):
    return BGEReranker(loader=lambda *a,**k:model, device='cpu',memory_check=lambda:None)

def test_order_ties_metadata_and_only_candidates():
    original=[hit(1),hit(2),hit(3)]; result=create(Model([0.1,0.9,0.9])).rerank('soru',original)
    assert [x['chunk_id'] for x in result]==['id2','id3','id1']
    assert [x['original_rank'] for x in result]==[2,3,1]
    assert [x['reranked_rank'] for x in result]==[1,2,3]
    assert [x['reranker_score'] for x in result]==[0.9,0.9,0.1]
    assert result[0]['metadata']==original[1]['metadata'] and result[0]['pdf_page']==2 and result[0]['printed_page']=='2-2'
    assert result[0]['cosine_similarity']==original[1]['similarity']
    assert not any('original_rank' in x for x in original)

def test_empty_and_less_than_three():
    reranker=create(Model([3,1]))
    assert reranker.rerank('soru',[])==[]
    assert len(reranker.rerank('soru',[hit(1),hit(2)]))==2

def test_load_failure_and_memory_guard():
    def fail(*a,**kw): raise OSError('load failure')
    with pytest.raises(RerankerLoadError): BGEReranker(loader=fail,device='cpu',memory_check=lambda:None)
    def unsafe(): raise MemorySafetyError('swap')
    with pytest.raises(MemorySafetyError): BGEReranker(loader=fail,device='cpu',memory_check=unsafe)

def test_real_swap_guard_decision(monkeypatch):
    import src.reranker as module
    monkeypatch.setattr(module.time,'sleep',lambda _:None)
    snapshots=iter([{'time':i,'page_size':16384,'swapins':0,'swapouts':i*300,'free_percent':50} for i in range(1,5)])
    monkeypatch.setattr(module,'memory_snapshot',lambda:next(snapshots))
    with pytest.raises(MemorySafetyError): module.ensure_memory_safe()
    snapshots=iter([{'time':i,'page_size':16384,'swapins':0,'swapouts':0,'free_percent':50} for i in range(1,5)])
    monkeypatch.setattr(module,'memory_snapshot',lambda:next(snapshots))
    module.ensure_memory_safe()
    snapshots=iter([{'time':i,'page_size':16384,'swapins':0,'swapouts':v,'free_percent':50} for i,v in enumerate([0,300,300,300],1)])
    monkeypatch.setattr(module,'memory_snapshot',lambda:next(snapshots))
    module.ensure_memory_safe()  # Tek örnekteki yükseliş sürekli baskı sayılmaz.

def test_swap_rises_during_rerank_stops_without_cpu_fallback():
    calls=[]
    def check():
        calls.append(1)
        if len(calls)>=5: raise MemorySafetyError('swap')
    model=Model([1,2,3])
    reranker=BGEReranker(loader=lambda *a,**kw:model,device='mps',memory_check=check)
    with pytest.raises(MemorySafetyError): reranker.rerank('soru',[hit(1),hit(2),hit(3)])
    assert reranker.device=='mps' and not model.to_calls

def test_mps_fallback_on_loading_and_prediction():
    model=Model([0.1]); calls=[]
    def loader(*a,**kw):
        calls.append(kw['device'])
        if kw['device']=='mps': raise RuntimeError('unsupported MPS op')
        return model
    r=BGEReranker(loader=loader,device='mps',memory_check=lambda:None)
    assert r.device=='cpu' and calls==['mps','cpu']
    class Failing(Model):
        def predict(self,*a,**kw):
            if not self.to_calls: raise NotImplementedError('MPS unsupported')
            return super().predict(*a,**kw)
    f=Failing([1]); r=BGEReranker(loader=lambda *a,**kw:f,device='mps',memory_check=lambda:None)
    assert r.rerank('soru',[hit(1)])[0]['chunk_id']=='id1' and r.device=='cpu' and f.to_calls==['cpu']

def test_metrics_require_judgments_and_recall_universe():
    with pytest.raises(ValueError): evaluate_ranking(['a'],{})
    with pytest.raises(ValueError): evaluate_ranking(['a','b'],{'a':2})
    m=evaluate_ranking(['a','b','c'],{'a':2,'b':0,'c':1})
    assert m['hit_rate_at_3']==1 and m['precision_at_3']==pytest.approx(2/3)
    assert m['recall_at_3'] is None and m['recall_at_10'] is None and m['mrr_at_10']==1
    m=evaluate_ranking(['a','b','c'],{'a':2,'b':0,'c':1},{'a','c','d'},True)
    assert m['recall_at_3']==pytest.approx(2/3)

def test_ranked_retriever_and_standard_rag_unchanged():
    original=[hit(1),hit(2)]
    class Retriever:
        def search(self,question,top_k=10): return original
    class LLM:
        model='fake'; parameters={}
        def generate(self,messages): return {'answer':'cevap [S1]','latency_ms':1,'prompt_eval_count':10,'eval_count':2,'context_estimate':{}}
    ranked=RankedRetriever(Retriever(),create(Model([0.0,1.0])))
    engine=AnswerEngine(llm=LLM(),retriever=Retriever()); engine._ranked_retriever=ranked
    normal=engine.answer('soru','rag'); new=engine.answer('soru','reranked_rag')
    assert normal.selected_chunks[0]['chunk_id']=='id1'
    assert new.selected_chunks[0]['chunk_id']=='id2' and new.citations[0]['pdf_page']==2
    assert new.retrieval_latency_ms>=0 and new.reranking_latency_ms>=0
