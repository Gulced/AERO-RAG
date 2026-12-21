import json
import pymupdf
import pytest
from pathlib import Path
from streamlit.testing.v1 import AppTest
from src.verification.schemas import VerificationStatus,ClaimVerification
from src.verification.policies import unverified,find_source
from src.verification.manual_verifier import ManualVerifier,build_package
from src.pdf_visuals import export_page
import ui.assistant as assistant


def source():return {'source_id':'S1','document_title':'FAA','text':'Original source text','pdf_page':17,'printed_page':'3-3','metadata':{'x':1}}

def test_unverified_and_matching():
    s=source();r=unverified('İddia',s)
    assert r.status==VerificationStatus.NOT_VERIFIED and r.source_text==s['text']
    with pytest.raises(ValueError):find_source('S2',[s])
    with pytest.raises(ValueError):find_source('S1',[s,s])

def test_manual_records_and_invalid_status():
    s=source();verifier=ManualVerifier([s],'harici model')
    r=verifier.verify('İddia','S1',VerificationStatus.SUPPORTED,'İlgili metin mevcut')
    assert r.source_text==s['text'] and r.pdf_page==17 and r.method=='manual_external_model_entry'
    with pytest.raises(ValueError):verifier.verify('İddia','S1','SUPPORTED','neden')
    with pytest.raises(ValueError):verifier.verify('İddia','S1',VerificationStatus.SUPPORTED,'')
    with pytest.raises(ValueError):ManualVerifier([s],'',method='api')

def test_package_preserves_sources_and_no_auto_verification():
    s=source();p=build_package('Soru','Cevap',[s])
    assert p['sources'][0]['text']==s['text'] and p['sources'][0]['printed_page']=='3-3'
    assert 'otomatik aktarım yok' in p['provenance'] and 'SUPPORTED' not in str(p.get('decision'))

def test_pdf_image_and_metadata(tmp_path):
    pdf=tmp_path/'source.pdf';out=tmp_path/'page.png'
    with pymupdf.open() as doc:
        page=doc.new_page();page.insert_text((30,50),'Test page');doc.save(pdf)
    meta=export_page(pdf,1,out,'doc','1','diyagram')
    assert out.exists() and meta['pdf_page']==1 and meta['printed_page']=='1' and meta['visual_analysis']=='not_performed'
    assert len(meta['source_sha256'])==64 and len(meta['image_sha256'])==64
    with pytest.raises(ValueError): export_page(pdf,2,out,'doc')

def test_streamlit_manual_panel_with_mock_answer(monkeypatch):
    class Fake:
        def __init__(self,**kwargs):pass
        def answer(self,*args,**kwargs):return {'mode':'rag','answer':'Yanıt [S1]','selected_chunks':[source()],'citations':[]}
    monkeypatch.setattr(assistant,'SequentialEngine',Fake)
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'),default_timeout=15);app.session_state['assistant_view']='Karşılaştırmalı Deney';app.run()
    app.sidebar.radio[0].set_value('Yapay Zekâ Asistanı').run();app.text_area[0].set_value('Soru');app.button[0].click().run()
    assert not app.exception and any('Henüz otomatik anlamsal doğrulama yapılmadı' in x.value for x in app.warning)
    assert any('Manuel değerlendirme paketi' in x.label for x in app.text_area)
