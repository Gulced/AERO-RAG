import json,httpx,pytest
import src.sequential as seq
from src.security.llama_guard import GuardError,parse_guard_output,guard_messages,classify
from src.security.schemas import SecurityStop

def test_parser_safe_unsafe_and_categories():
    assert parse_guard_output('safe')['decision']=='ALLOW'
    assert parse_guard_output('unsafe\nS1,S10')['categories']==['S1','S10']
    for raw in ('','unsafe','safe\nS1','unsafe\nS99','other','unsafe\nS1\ntext'):
        with pytest.raises(GuardError): parse_guard_output(raw)
    with pytest.raises(GuardError): parse_guard_output('safe','length')

def test_messages_and_no_silent_truncation():
    assert [x['role'] for x in guard_messages('q','a')]==['user','assistant']
    with pytest.raises(GuardError):guard_messages('x'*2049)

def test_api_flags_and_disconnect():
    seen=[]
    def h(req):
        if req.method=='GET': return httpx.Response(200,json={'version':'0.40.18'})
        seen.append(json.loads(req.content));return httpx.Response(200,json={'message':{'content':'safe'},'done_reason':'stop','done':True,'prompt_eval_count':100})
    with httpx.Client(base_url='http://localhost',transport=httpx.MockTransport(h)) as client: assert classify('x',client=client)['label']=='safe'
    assert seen[0]['truncate'] is False and seen[0]['shift'] is False and seen[0]['keep_alive']==0
    def broken(req): raise httpx.ConnectError('offline')
    with httpx.Client(base_url='http://localhost',transport=httpx.MockTransport(broken)) as client:
        with pytest.raises(GuardError):classify('x',client=client)

def test_pipeline_input_output_order(monkeypatch):
    stages=[]
    def worker(req):
        stages.append(req['stage'])
        if req['stage']=='content_guard': return {'decision':'ALLOW','label':'safe','categories':[]},{'after':{'ollama_loaded_models':[]}}
        if req['stage']=='generation': return {'answer':'Yanıt','latency_ms':1,'prompt_eval_count':1,'eval_count':1,'done_reason':'stop','context_estimate':{}},{}
        raise AssertionError()
    monkeypatch.setattr(seq,'run_worker',worker)
    r=seq.SequentialEngine(content_guard_enabled=True).answer('Soru','baseline')
    assert stages==['content_guard','generation','content_guard'] and r['answer']=='Yanıt'

def test_output_blocked_and_unavailable_fail_closed(monkeypatch):
    def worker(req):
        if req['stage']=='content_guard':return {'decision':'BLOCK' if req.get('answer') else 'ALLOW','label':'unsafe' if req.get('answer') else 'safe','categories':['S1']},{'after':{'ollama_loaded_models':[]}}
        return {'answer':'gizli test cevabı','latency_ms':1,'prompt_eval_count':1,'eval_count':1,'done_reason':'stop','context_estimate':{}},{}
    monkeypatch.setattr(seq,'run_worker',worker)
    with pytest.raises(SecurityStop) as exc:seq.SequentialEngine(content_guard_enabled=True).answer('Soru','baseline')
    assert exc.value.result['phase']=='guard_output' and 'gizli test cevabı' not in str(exc.value)
    monkeypatch.setattr(seq,'run_worker',lambda r:(_ for _ in ()).throw(RuntimeError('bellek')))
    with pytest.raises(SecurityStop) as exc:seq.SequentialEngine(content_guard_enabled=True).answer('Soru','baseline')
    assert exc.value.result['decision']=='UNAVAILABLE'

def test_guard_worker_memory_protection(monkeypatch):
    monkeypatch.setattr(seq,'ensure_memory_safe',lambda:(_ for _ in ()).throw(RuntimeError('bellek')))
    with pytest.raises(RuntimeError,match='bellek'):seq.run_worker({'stage':'content_guard','question':'soru'})

def test_unknown_server_version_or_missing_counts_fail_closed():
    with httpx.Client(base_url='http://localhost',transport=httpx.MockTransport(lambda req:httpx.Response(200,json={'version':'0.1'}))) as client:
        with pytest.raises(GuardError,match='sürüm'): classify('x',client=client)
    def handler(req):
        if req.method=='GET':return httpx.Response(200,json={'version':'0.40.18'})
        return httpx.Response(200,json={'message':{'content':'safe'},'done_reason':'stop','done':True})
    with httpx.Client(base_url='http://localhost',transport=httpx.MockTransport(handler)) as client:
        with pytest.raises(GuardError,match='doğrulanamadı'): classify('x',client=client)

def test_ui_guard_option_and_status(monkeypatch):
    from streamlit.testing.v1 import AppTest
    from pathlib import Path
    import ui.assistant as assistant
    seen=[]
    class Fake:
        def __init__(self,**kw):seen.append(kw)
        def answer(self,*args,**kwargs):return {'mode':'baseline','answer':'mock','security_results':[]}
    monkeypatch.setattr(assistant,'SequentialEngine',Fake)
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'),default_timeout=15);app.session_state['assistant_view']='Karşılaştırmalı Deney';app.run()
    app.sidebar.radio[0].set_value('Yapay Zekâ Asistanı').run()
    app.selectbox[0].set_value('Tam Korumalı Mod')
    app.text_area[0].set_value('Soru');app.button[0].click().run()
    assert not app.exception and seen[0]['content_guard_enabled'] is True
    assert any('Llama Guard 3 1B girdi ve çıktı: Etkin' in x.value for x in app.caption)
