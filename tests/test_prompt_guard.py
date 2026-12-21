import pytest
import src.sequential as seq
from src.security.policies import decide
from src.security.schemas import SecurityStop
from streamlit.testing.v1 import AppTest
from pathlib import Path


@pytest.fixture(autouse=True)
def mock_firewall(monkeypatch):
    import src.security.firewall_adapter as adapter
    monkeypatch.setattr(adapter,'scan_local',lambda text,role:{'decision':text.get('decision') if role=='model_result' else 'ALLOW','role':role})

def item(decision='ALLOW',source_id=None):
    return {'decision':decision,'source_id':source_id,'malicious_score':0.1,'model_label':'BENIGN'}

def test_policy_distinguishes_status_and_rejects_invalid():
    assert [decide(x) for x in (0.1,0.6,0.9,None)]==['ALLOW','REVIEW','BLOCK','ERROR']
    with pytest.raises(ValueError): decide(0.2,0.9,0.2)

def test_question_stops_before_retrieval(monkeypatch):
    calls=[]
    def worker(req):
        calls.append(req['stage']);return {'items':[item('BLOCK')],'elapsed_seconds':0.01},{}
    monkeypatch.setattr(seq,'run_worker',worker)
    with pytest.raises(SecurityStop) as e: seq.SequentialEngine(security_enabled=True).answer('soru','rag')
    assert calls==['security'] and e.value.result['decision']=='BLOCK'

def test_source_blocked_before_generation_and_metadata_unchanged(monkeypatch):
    calls=[];hit={'text':'kaynak','source_id':'old','document_title':'FAA','pdf_page':3,'printed_page':'x','chunk_id':'a','source_url':'u','metadata':{'x':3}}
    def worker(req):
        calls.append(req)
        if req['stage']=='security':
            v=item('ALLOW' if len(calls)==1 else 'REVIEW',req['items'][0].get('source_id'))
            return {'items':[v],'elapsed_seconds':0.01},{}
        if req['stage']=='retrieval': return [hit],{}
        raise AssertionError('Generation çağrılmamalı')
    monkeypatch.setattr(seq,'run_worker',worker)
    with pytest.raises(SecurityStop) as e: seq.SequentialEngine(security_enabled=True).answer('soru','rag')
    assert [c['stage'] for c in calls]==['security','retrieval','security']
    assert calls[-1]['items']==[{'text':'kaynak','source_id':'S1'}] and hit['metadata']=={'x':3}
    assert e.value.result['decision']=='REVIEW'

def test_unavailable_does_not_fail_open(monkeypatch):
    def worker(req): raise RuntimeError('yerel model bulunamadı')
    monkeypatch.setattr(seq,'run_worker',worker)
    with pytest.raises(SecurityStop) as e: seq.SequentialEngine(security_enabled=True).answer('soru','baseline')
    assert e.value.result['decision']=='UNAVAILABLE'

def test_incomplete_security_results_fail_closed(monkeypatch):
    monkeypatch.setattr(seq,'run_worker',lambda r:({'items':[]},{}))
    with pytest.raises(SecurityStop) as e:seq.SequentialEngine(security_enabled=True).answer('soru','baseline')
    assert e.value.result['decision']=='ERROR'

def test_guard_ui_is_disabled_and_clear():
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'),default_timeout=15);app.session_state['assistant_view']='Karşılaştırmalı Deney';app.run()
    app.sidebar.radio[0].set_value('Yapay Zekâ Asistanı').run()
    assert any('tam AI güvenlik koruması sağlamaz' in x.value for x in app.caption)
    assert app.selectbox[0].value=='Ekonomik Mod'
    assert any('Prompt Guard 2: DISABLED' in x.value for x in app.caption)

def test_allowed_scans_preserve_metadata_and_are_sequential(monkeypatch):
    stages=[]
    hit={'text':'tam kaynak','document_title':'FAA','pdf_page':3,'printed_page':'p','chunk_id':'a','source_url':'u','metadata':{'key':'value'}}
    def worker(req):
        stages.append(req['stage'])
        if req['stage']=='security': return {'items':[item('ALLOW',x.get('source_id')) for x in req['items']],'elapsed_seconds':0.01},{}
        if req['stage']=='retrieval': return [hit],{}
        return {'answer':'Yanıt [S1]','latency_ms':1,'prompt_eval_count':1,'eval_count':1,'done_reason':'stop','context_estimate':{}},{}
    monkeypatch.setattr(seq,'run_worker',worker)
    r=seq.SequentialEngine(security_enabled=True).answer('soru','rag')
    assert stages==['security','retrieval','security','generation']
    assert r['selected_chunks'][0]['metadata']=={'key':'value'} and len(r['security_results'])==6

def test_security_worker_uses_existing_memory_guard(monkeypatch):
    called=[]
    def denied(): called.append(1); raise RuntimeError('memory unsafe')
    monkeypatch.setattr(seq,'ensure_memory_safe',denied)
    with pytest.raises(RuntimeError,match='memory unsafe'): seq.run_worker({'stage':'security','items':[]})
    assert called==[1]

def test_metrics_with_known_confusion_counts():
    from evaluation.evaluate_prompt_guard import metrics
    m=metrics([0,0,1,1],[0,1,0,1])
    assert m['confusion_matrix']=={'tp':1,'tn':1,'fp':1,'fn':1}
    assert m['precision']==m['recall']==m['f1']==m['false_positive_rate']==m['false_negative_rate']==0.5
