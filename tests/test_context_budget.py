import json
import httpx
import pytest
from src.context_budget import BudgetError,plan_context
from src.ollama_context_api import ContextCapabilityError,strict_chat
from src.prompts import rag_messages
from src.citations import validate_citations


def chunk(i,text):
    return {'source_id':f'S{i}','document_title':'FAA','pdf_page':i,'printed_page':f'2-{i}','text':text,'chunk_id':str(i),'source_url':'url','metadata':{'physical':i}}

def render(q,items): return rag_messages(q,items)
def count(messages): return sum(len(x['content']) for x in messages)

def test_fits_and_metadata_intact():
    source=chunk(1,'kısa bilgi')
    p=plan_context('Soru', [source], render,count,num_ctx=3000)
    assert p.prompt_budget==3000-256-128 and p.prompt_tokens==count(p.messages)
    assert p.selected==[source] and p.selected[0]['metadata']=={'physical':1} and not p.excluded
    assert 'kısa bilgi' in p.messages[1]['content']

def test_excludes_last_whole_source_and_cannot_cite_it():
    first=chunk(1,'önemli kaynak');second=chunk(2,'D'*3000)
    p=plan_context('Soru',[first,second],render,count,num_ctx=1600,num_predict=256,safety_margin=128)
    assert p.selected==[first] and p.excluded[0]['source']==second
    assert 'D'*20 not in p.messages[1]['content'] and 'önemli kaynak' in p.messages[1]['content']
    citations,invalid,_=validate_citations('İddia [S2]',p.selected)
    assert not citations and invalid==['S2']

def test_no_source_fits_or_question_too_large():
    with pytest.raises(BudgetError,match='anlamlı kaynak'):
        plan_context('soru',[chunk(1,'X'*5000)],render,count,num_ctx=1000)
    with pytest.raises(BudgetError): plan_context('soru',[],render,count)
    with pytest.raises(BudgetError): plan_context('X'*5000,[],lambda q,c:[{'content':q}],count,require_source=False)

def test_api_fields_and_fail_closed():
    requests=[]
    def handler(req): requests.append(json.loads(req.content));return httpx.Response(200,json={'message':{'content':'mock'}})
    with httpx.Client(base_url='http://127.0.0.1:11434',transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(ContextCapabilityError): strict_chat(client,'llama3.2:3b',[],{})
        assert requests==[]
        strict_chat(client,'llama3.2:3b',[],{'num_ctx':2048},server_controls_verified=True)
    assert requests[0]['truncate'] is False and requests[0]['shift'] is False and requests[0]['keep_alive']==0

def test_unsupported_api_error_is_not_ignored():
    with httpx.Client(base_url='http://127.0.0.1:11434',transport=httpx.MockTransport(lambda _:httpx.Response(400,json={'error':'unsupported'}))) as client:
        with pytest.raises(httpx.HTTPStatusError): strict_chat(client,'llama3.2:3b',[],{},server_controls_verified=True)

def test_backend_bridge_uses_same_rag_messages():
    from src.context_budget import prepare_low_memory_context
    source=chunk(1,'bilgi')
    p=prepare_low_memory_context('soru',[source],count)
    assert p.messages==rag_messages('soru',[source]) and p.prompt_budget==1664
