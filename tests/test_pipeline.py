import numpy as np
import pymupdf
import pytest
from src.pdf_loader import Page, load_pdf
from src.chunker import make_chunks
from src.embeddings import Embedder
from src.vector_store import VectorStore
from src.retriever import Retriever

@pytest.fixture(scope='session')
def embedder():
    return Embedder()

@pytest.fixture
def page():
    text=' '.join(f'Safety risk management procedure number {i}.' for i in range(180))
    return Page('doc','Example','x.pdf','https://example.org',3,'2-1',text,False)

def test_pdf_number_and_empty(tmp_path):
    path=tmp_path/'test.pdf'; d=pymupdf.open()
    d.new_page(); p=d.new_page(); p.insert_text((72,72),'A meaningful aviation safety management procedure for pilots.')
    d.save(path); d.close()
    pages=load_pdf(path,{'document_id':'x','title':'Example','source_url':'https://example.org'})
    assert [p.pdf_page for p in pages]==[1,2]
    assert pages[0].text=='' and 'aviation safety' in pages[1].text
    assert pages[0].printed_page==''

def test_chunk_limits_overlap_metadata_and_ids(page,embedder):
    chunks=make_chunks(page,embedder.tokenizer,chunk_size=80,overlap=15,max_length=embedder.max_length)
    assert len(chunks)>2 and len({c[0] for c in chunks})==len(chunks)
    assert chunks==make_chunks(page,embedder.tokenizer,chunk_size=80,overlap=15,max_length=embedder.max_length)
    tok=embedder.tokenizer
    for ident,text,meta in chunks:
        assert meta['chunk_id']==ident and meta['pdf_page']==3 and meta['printed_page']=='2-1'
        assert set(meta)=={'chunk_id','document_id','document_title','filename','pdf_page','printed_page','chunk_index','source_url','token_count','has_visual_content'}
        assert meta['token_count']==len(tok('passage: '+text,add_special_tokens=True,truncation=False)['input_ids']) <= embedder.max_length
        assert len(tok(text,add_special_tokens=False)['input_ids']) <= 80
    offsets=tok(page.text,add_special_tokens=False,return_offsets_mapping=True,truncation=False)['offset_mapping']
    positions=[page.text.index(chunk[1]) for chunk in chunks]
    for i,(a,b) in enumerate(zip(chunks,chunks[1:])):
        left=positions[i+1]; right=positions[i]+len(a[1])
        assert right > left and a[1][- (right-left):] == b[1][:right-left]
        assert sum(start >= left and end <= right for start,end in offsets) == 15

def test_embedding_validation(embedder):
    v=embedder.passages(['Safety management protects aviation operations.'])
    assert v.shape==(1,384) and np.isfinite(v).all() and np.allclose(np.linalg.norm(v,axis=1),1,atol=1e-4)
    assert embedder.query('Havacılık emniyeti nedir?').shape==(384,)
    with pytest.raises(ValueError): embedder.passages(['safety '*1000])

def test_store_idempotence_restart_and_retrieval(tmp_path,page,embedder):
    chunks=make_chunks(page,embedder.tokenizer,chunk_size=80,overlap=15,max_length=embedder.max_length)[:2]
    vectors=embedder.passages([c[1] for c in chunks])
    store=VectorStore(tmp_path,'test_collection'); store.upsert(chunks,vectors); store.upsert(chunks,vectors)
    assert store.collection.count()==2
    reopened=VectorStore(tmp_path,'test_collection')
    result=Retriever(store=reopened,embedder=embedder).search('safety management',top_k=1)
    assert len(result)==1
    hit=result[0]
    assert {'text','document_title','pdf_page','printed_page','chunk_id','distance','similarity'} <= hit.keys()
    assert hit['similarity']==pytest.approx(1-hit['distance'])
    assert hit['pdf_page']==3 and hit['chunk_id'] in {c[0] for c in chunks}
