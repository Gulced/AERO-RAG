"""Açık embedding kullanan kalıcı Chroma koleksiyonu."""
from pathlib import Path
import chromadb
from .config import DB_DIR, COLLECTION

class VectorStore:
    def __init__(self, path=DB_DIR, name=COLLECTION, create=True):
        self.client=chromadb.PersistentClient(path=str(Path(path)))
        self.collection=(self.client.get_or_create_collection(name=name, metadata={'hnsw:space':'cosine'}, embedding_function=None)
                         if create else self.client.get_collection(name=name,embedding_function=None))
        if self.collection.metadata.get('hnsw:space') != 'cosine':
            raise ValueError('Koleksiyon cosine mesafesi kullanmıyor')
    def upsert(self, chunks, vectors):
        if len(chunks) != len(vectors): raise ValueError('Kayıt ve vektör sayısı eşleşmiyor')
        for i in range(0,len(chunks),256):
            part=chunks[i:i+256]
            self.collection.upsert(ids=[c[0] for c in part],documents=[c[1] for c in part],metadatas=[c[2] for c in part],embeddings=vectors[i:i+256].tolist())
    def search(self, vector, top_k=10):
        if top_k < 1: raise ValueError('top_k pozitif olmalı')
        if self.collection.count() == 0: return []
        result=self.collection.query(query_embeddings=[vector.tolist()], n_results=min(top_k,self.collection.count()),include=['documents','metadatas','distances'])
        return [{'text':text,'document_title':meta['document_title'],'pdf_page':meta['pdf_page'],'printed_page':meta['printed_page'],'chunk_id':meta['chunk_id'],'source_url':meta['source_url'],'distance':float(dist),'similarity':1.0-float(dist),'metadata':meta} for text,meta,dist in zip(result['documents'][0],result['metadatas'][0],result['distances'][0])]
    def all_chunks(self):
        result=self.collection.get(include=['documents','metadatas'])
        return [{'text':text,'document_title':meta['document_title'],'pdf_page':meta['pdf_page'],'printed_page':meta['printed_page'],'chunk_id':meta['chunk_id'],'source_url':meta['source_url'],'metadata':meta} for text,meta in zip(result['documents'],result['metadatas'])]
