import json
import pytest
from src.structured import validate_output, generate_structured, messages_for
from src.rag import AnswerEngine

SOURCE={'source_id':'S1','document_title':'Belge','pdf_page':12,'printed_page':'2-4','chunk_id':'c1','source_url':'https://example.org','text':'Kaynak metni'}
def raw(claims,status='answered',limitations=None):
    return json.dumps({'answer_status':status,'claims':claims,'limitations':limitations or []})

def test_valid_schema_source_mapping():
    v=validate_output(raw([{'text':'İddia','source_ids':['S1']}]),'rag',[SOURCE])
    assert v['schema_valid'] and v['json_valid'] and not v['errors']
    assert v['citations'][0]['pdf_page']==12 and v['citations'][0]['printed_page']=='2-4'
    assert v['citations'][0]['chunk_id']=='c1' and not v['invalid_source_ids']

def test_invalid_json_missing_types_and_sources():
    assert not validate_output('{','rag',[SOURCE])['json_valid']
    assert not validate_output('{"answer_status":"answered"}','rag',[SOURCE])['schema_valid']
    assert not validate_output(raw([{'text':12,'source_ids':['S1']}]),'rag',[SOURCE])['schema_valid']
    v=validate_output(raw([{'text':'İddia','source_ids':[]}]),'rag',[SOURCE])
    assert not v['schema_valid'] and v['missing_source_claims']==[0]
    v=validate_output(raw([{'text':'İddia','source_ids':['S99']}]),'rag',[SOURCE])
    assert v['schema_valid'] and v['invalid_source_ids']==['S99'] and not v['citations']

def test_insufficient_and_baseline():
    v=validate_output(raw([],status='insufficient_evidence'),'rag',[SOURCE])
    assert v['schema_valid'] and not v['citations']
    assert not validate_output(raw([{'text':'X','source_ids':['S1']}],status='insufficient_evidence'),'rag',[SOURCE])['schema_valid']
    assert validate_output(raw([{'text':'İddia'}]),'baseline',[])['schema_valid']
    assert not validate_output(raw([{'text':'İddia','source_ids':['S1']}]),'baseline',[])['schema_valid']

def test_no_retrieval_and_common_instructions():
    class Dummy:
        model='dummy'; parameters={}
        def generate(self,*a,**kw): raise AssertionError('Kaynak yokken model çağrılmamalı')
    r=generate_structured(Dummy(),'soru','rag',[])
    assert r['validation']['data'] is None and r['validation']['json_valid'] is None and r['raw_output'] is None
    baseline=messages_for('soru','baseline',[],'improved')[0]['content']
    rag=messages_for('soru','rag',[SOURCE],'improved')[0]['content']
    from src.structured import COMMON
    assert baseline.startswith(COMMON) and rag.startswith(COMMON)

def test_structured_schema_passed_to_client():
    from src.llm import OllamaLLM
    from types import SimpleNamespace
    class Client:
        def chat(self,**kwargs):
            assert kwargs['format']['properties']['claims']
            return SimpleNamespace(message=SimpleNamespace(content=raw([{'text':'Metin','source_ids':['S1']}])),eval_count=30,prompt_eval_count=100,done_reason='stop')
    r=generate_structured(OllamaLLM(client=Client()),'soru','rag',[SOURCE])
    assert r['validation']['schema_valid'] and r['validation']['citations'][0]['source_id']=='S1'
