"""Bağımsız baseline ve kaynak sınırlı RAG orkestrasyonu."""
import time
from .config import RETRIEVAL_TOP_K, CONTEXT_CHUNKS, LLM_MODEL
from .llm import OllamaLLM
from .prompts import baseline_messages, rag_messages, INSUFFICIENT
from .citations import validate_citations
from .schemas import GenerationResult

class AnswerEngine:
    def __init__(self, llm=None, retriever=None, retriever_factory=None, model=LLM_MODEL):
        self.llm=llm or OllamaLLM(model=model); self._retriever=retriever; self._retriever_factory=retriever_factory; self._ranked_retriever=None
    def _get_retriever(self):
        if self._retriever is None:
            if self._retriever_factory: self._retriever=self._retriever_factory()
            else:
                from .retriever import Retriever
                self._retriever=Retriever()
        return self._retriever
    def _get_ranked_retriever(self):
        if self._ranked_retriever is None:
            from .reranker import BGEReranker
            from .ranked_retriever import RankedRetriever
            # Check and load the larger model first, before also loading the embedding model.
            reranker=BGEReranker()
            self._ranked_retriever=RankedRetriever(self._get_retriever(),reranker)
        return self._ranked_retriever
    def answer_structured(self, question, mode, prompt_variant='improved'):
        from .structured import generate_structured
        if not question.strip(): raise ValueError('Soru boş olamaz')
        if mode not in ('baseline','rag','reranked_rag'): raise ValueError('Geçersiz mod')
        start=time.perf_counter(); retrieved=[]; selected=[]; retrieval_ms=0.0; rerank_ms=0.0
        if mode!='baseline':
            searcher=self._get_ranked_retriever() if mode=='reranked_rag' else self._get_retriever()
            tick=time.perf_counter(); retrieved=searcher.search(question,top_k=RETRIEVAL_TOP_K)
            retrieval_ms=(time.perf_counter()-tick)*1000
            if mode=='reranked_rag': retrieval_ms,rerank_ms=searcher.retrieval_ms,searcher.reranking_ms
            selected=[dict(c,source_id=f'S{i+1}') for i,c in enumerate(retrieved[:CONTEXT_CHUNKS])]
        output=generate_structured(self.llm,question,'baseline' if mode=='baseline' else 'rag',selected,prompt_variant)
        return {'question':question,'mode':mode,'model':self.llm.model,'generation_parameters':dict(self.llm.parameters),
                'retrieved_chunks':retrieved,'selected_chunks':selected,'retrieval_latency_ms':retrieval_ms,'reranking_latency_ms':rerank_ms,
                'total_latency_ms':(time.perf_counter()-start)*1000,
                'notice':'Kaynak kimlikleri anlamsal doğruluk garantisi değildir.' if mode!='baseline' else 'Bu yanıt doküman destekli değildir.',**output}
    def answer(self, question, mode):
        if not question.strip(): raise ValueError('Soru boş olamaz')
        if mode not in ('baseline','rag','reranked_rag'): raise ValueError('Geçersiz mod')
        start=time.perf_counter()
        result=GenerationResult(question=question,mode=mode,model=self.llm.model,generation_parameters=dict(self.llm.parameters))
        if mode=='baseline':
            result.notice='Bu yanıt doküman destekli değildir.'
            messages=baseline_messages(question)
        else:
            searcher=self._get_ranked_retriever() if mode=='reranked_rag' else self._get_retriever()
            tick=time.perf_counter(); result.retrieved_chunks=searcher.search(question,top_k=RETRIEVAL_TOP_K)
            result.retrieval_latency_ms=(time.perf_counter()-tick)*1000
            if mode=='reranked_rag': result.retrieval_latency_ms,result.reranking_latency_ms=searcher.retrieval_ms,searcher.reranking_ms
            result.selected_chunks=[dict(c,source_id=f'S{i+1}') for i,c in enumerate(result.retrieved_chunks[:CONTEXT_CHUNKS])]
            result.notice='Kaynak kimliği eşleşmesi, kaynakların iddiaları anlamsal olarak desteklediğini garanti etmez.'
            if not result.selected_chunks:
                result.answer=INSUFFICIENT; result.citation_validation_status='no_retrieval_results'
                result.total_latency_ms=(time.perf_counter()-start)*1000
                return result
            messages=rag_messages(question,result.selected_chunks)
        response=self.llm.generate(messages)
        result.answer=response['answer']; result.generation_latency_ms=response['latency_ms']
        result.prompt_eval_count=response['prompt_eval_count']; result.eval_count=response['eval_count']; result.context_estimate=response['context_estimate']
        if mode!='baseline':
            result.citations,result.invalid_citations,result.citation_validation_status=validate_citations(result.answer,result.selected_chunks)
            if result.citation_validation_status == 'no_citations':
                result.notice += ' Yanıtta doğrulanabilir kaynak kimliği bulunamadı.'
            elif result.invalid_citations:
                result.notice += ' Yanıtta geçersiz kaynak kimlikleri var.'
        result.total_latency_ms=(time.perf_counter()-start)*1000
        return result
