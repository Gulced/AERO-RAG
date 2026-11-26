import json
import pytest
from pathlib import Path
from src.multimodal.checkpoint import identity,load,save,cached,page_metadata
from src.multimodal.schemas import VisualAnalysis
import src.sequential as seq
from streamlit.testing.v1 import AppTest

def test_actual_page_metadata_and_hashes():
    m,p=page_metadata(116);assert m['pdf_page']==116 and m['printed_page']=='E-2' and p.exists()
    with pytest.raises(ValueError):page_metadata(115)

def test_atomic_checkpoint_and_mismatch(tmp_path):
    path=tmp_path/'cp.json';d=load(path);d['results']['116']={'description':'x'};save(d,path)
    assert load(path)['results']['116']['description']=='x'
    d['identity']['revision']='different'
    with pytest.raises(ValueError):save(d,path)
    assert not list(tmp_path.glob('.vlm_*'))

def test_invalid_output_and_memory_protection(monkeypatch):
    with pytest.raises(ValueError):VisualAnalysis('m','r','d',116,'E-2','a','b','',1).as_dict()
    monkeypatch.setattr(seq,'ensure_memory_safe',lambda:(_ for _ in ()).throw(RuntimeError('bellek')))
    with pytest.raises(RuntimeError,match='bellek'):seq.run_worker({'stage':'vlm','page':116})

def test_knowledge_ui_without_model_loading():
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'),default_timeout=15).run()
    app.radio[0].set_value('Bilgi Tabanı').run()
    assert not app.exception and any('gerçek model analizi kaydı yok' in x.value for x in app.info)
