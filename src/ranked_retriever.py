"""Mevcut retrieval sıralamasını değiştirmeden isteğe bağlı ikinci aşama."""
import time
class RankedRetriever:
    def __init__(self,retriever,reranker):
        self.retriever=retriever; self.reranker=reranker
        self.retrieval_ms=0.0; self.reranking_ms=0.0; self.original=[]
    def search(self,question,top_k=10):
        t=time.perf_counter(); self.original=self.retriever.search(question,top_k=top_k); self.retrieval_ms=(time.perf_counter()-t)*1000
        t=time.perf_counter(); results=self.reranker.rerank(question,self.original); self.reranking_ms=(time.perf_counter()-t)*1000
        return results
