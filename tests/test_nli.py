import pytest
from src.verification.nli_verifier import validate_claim,LABELS
import src.sequential as seq

def test_claim_rejections_and_label_mapping():
    for claim in ('','nedir?','Soru?'):
        with pytest.raises(ValueError): validate_claim(claim,'Soru?')
    assert LABELS['entailment']=='SUPPORTED' and LABELS['neutral']=='INSUFFICIENT_EVIDENCE' and LABELS['contradiction']=='CONTRADICTED'

def test_memory_guard_on_nli(monkeypatch):
    monkeypatch.setattr(seq,'ensure_memory_safe',lambda:(_ for _ in ()).throw(RuntimeError('bellek')))
    with pytest.raises(RuntimeError,match='bellek'):seq.run_worker({'stage':'nli','items':[]})

def test_conflicting_sources_never_hidden():
    from src.verification.policies import summarize_sources
    r=summarize_sources([{'decision':'SUPPORTED'},{'decision':'CONTRADICTED'}])
    assert r['status']=='NOT_VERIFIED' and 'çelişki' in r['reason']

def test_nli_ui_manual_claim_without_model(monkeypatch):
    from pathlib import Path
    from streamlit.testing.v1 import AppTest
    import ui.assistant as assistant
    class Fake:
        def __init__(self,**kwargs):pass
        def answer(self,*args,**kwargs):return {'mode':'rag','answer':'Yanıt','selected_chunks':[{'source_id':'S1','text':'source text','pdf_page':1,'printed_page':'1','document_title':'FAA'}],'citations':[]}
    monkeypatch.setattr(assistant,'SequentialEngine',Fake)
    monkeypatch.setattr(seq,'run_worker',lambda req:({'model':'test-model','items':[{'nli_label':'neutral','score':0.9,'decision':'INSUFFICIENT_EVIDENCE','elapsed_seconds':0.01}]},{}))
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'),default_timeout=15);app.session_state['assistant_view']='Karşılaştırmalı Deney';app.run()
    app.sidebar.radio[0].set_value('Yapay Zekâ Asistanı').run();app.text_area[0].set_value('Soru');app.button[0].click().run()
    next(x for x in app.text_area if x.label=='Atomik iddia').set_value('Doğrulanacak iddia')
    next(x for x in app.button if x.label=='Yerel NLI ile denetle').click().run()
    assert not app.exception and any('INSUFFICIENT_EVIDENCE' in str(x.value) for x in app.markdown)
    assert any('Yalnız bağlam kaynağı' in x.value for x in app.caption)

def test_multiclass_metrics_and_undefined_precision():
    from evaluation.nli_review import scores
    r=scores(['entailment','neutral','contradiction'],['entailment','contradiction','contradiction'])
    assert r['confusion_matrix']['neutral']['contradiction']==1
    assert r['per_class']['neutral']['precision'] is None and r['per_class']['neutral']['recall']==0
    assert r['accuracy']==pytest.approx(2/3)
