"""python -m src.ingest: kaynakları doğrula ve güvenli şekilde indeksle."""
import hashlib, json, os, time
from collections import Counter
from datetime import datetime, timezone
import argparse
from dataclasses import replace
from .config import SOURCES, PDF_DIR, DB_DIR, MANIFEST, MODEL, COLLECTION, CHUNK_SIZE, CHUNK_OVERLAP, BATCH_SIZE, PIPELINE_VERSION, DB_DIR_V2, COLLECTION_V2, PIPELINE_VERSION_V2
from .cleaning import clean_text
from .pdf_loader import load_pdf
from .chunker import make_chunks
from .embeddings import Embedder
from .vector_store import VectorStore

def atomic_json(path, data):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    os.replace(tmp,path)

def run(clean=False):
    db_dir,collection,version=(DB_DIR_V2,COLLECTION_V2,PIPELINE_VERSION_V2) if clean else (DB_DIR,COLLECTION,PIPELINE_VERSION)
    manifest=db_dir/'index_manifest.json' if clean else MANIFEST
    started=time.perf_counter()
    sources=json.loads(SOURCES.read_text(encoding='utf-8'))
    if not sources or len({s['document_id'] for s in sources}) != len(sources): raise ValueError('Kaynak kimlikleri eksik veya yineleniyor')
    hashes={}
    for s in sources:
        name=s['filename']
        if os.path.basename(name)!=name: raise ValueError('Geçersiz dosya adı')
        digest=hashlib.sha256((PDF_DIR/name).read_bytes()).hexdigest()
        if digest != s['sha256']: raise ValueError(f'Kaynak hash uyuşmazlığı: {name}')
        hashes[s['document_id']]=digest
    identity={'pipeline_version':version,'model':MODEL,'collection':collection,'chunk_size':CHUNK_SIZE,'chunk_overlap':CHUNK_OVERLAP,'batch_size':BATCH_SIZE,'distance':'cosine','sources':hashes}
    db_dir.mkdir(parents=True,exist_ok=True)
    # Do not create or modify a Chroma DB before checking ownership/identity.
    if manifest.exists():
        old=json.loads(manifest.read_text())
        if old.get('identity') != identity: raise RuntimeError('İndeks parametreleri veya kaynaklar değişti; mevcut veriler korunuyor. Yeni bir indeks konumu seçin.')
    elif any(db_dir.iterdir()):
        raise RuntimeError('Manifesti olmayan mevcut veritabanı korunuyor; indeksleme durduruldu.')
    else:
        atomic_json(manifest,{'identity':identity,'status':'building'})
    embedder=Embedder(); store=VectorStore(path=db_dir,name=collection)
    pages=[]
    for source in sources:
        current=load_pdf(PDF_DIR/source['filename'],source)
        if len(current)!=source['page_count']: raise ValueError('PDF sayfa sayısı kaynak kaydıyla eşleşmiyor')
        pages.extend(replace(p,text=clean_text(p.text)) for p in current) if clean else pages.extend(current)
    chunks=[chunk for page in pages if page.text for chunk in make_chunks(page,embedder.tokenizer,max_length=embedder.max_length)]
    ids={x[0] for x in chunks}
    if len(ids)!=len(chunks): raise ValueError('Yinelenen chunk kimliği')
    # Refuse unexpected entries; never remove other user data.
    existing=set(store.collection.get(include=[])['ids'])
    if not existing.issubset(ids): raise RuntimeError('Koleksiyonda beklenmeyen kayıtlar var; veriler korunuyor.')
    embedding_seconds=0.0
    for i in range(0,len(chunks),BATCH_SIZE):
        batch=chunks[i:i+BATCH_SIZE]
        tick=time.perf_counter(); vectors=embedder.passages([x[1] for x in batch]); embedding_seconds+=time.perf_counter()-tick
        store.upsert(batch,vectors)
        if i % (BATCH_SIZE*10)==0: print(f'İşlenen chunk: {min(i+len(batch),len(chunks))}/{len(chunks)}',flush=True)
    if store.collection.count()!=len(chunks): raise RuntimeError('Koleksiyon sayısı doğrulanamadı')
    stats={'total_pages':len(pages),'indexable_pages':sum(bool(p.text) for p in pages),'skipped_pages':{s['document_id']:[p.pdf_page for p in pages if p.document_id==s['document_id'] and not p.text] for s in sources},'chunks_by_document':dict(Counter(x[2]['document_id'] for x in chunks)),'total_chunks':len(chunks),'average_tokens_including_prefix_and_special':sum(x[2]['token_count'] for x in chunks)/len(chunks),'embedding_seconds':embedding_seconds,'total_seconds':time.perf_counter()-started,'device':embedder.device}
    atomic_json(manifest,{'identity':identity,'status':'complete','chunk_count':len(chunks),'completed_at':datetime.now(timezone.utc).isoformat(),'statistics':stats})
    print(json.dumps(stats,ensure_ascii=False,indent=2))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--clean',action='store_true',help='temizlenmiş v2 indeksini ayrı dizinde oluştur')
    run(clean=parser.parse_args().clean)
