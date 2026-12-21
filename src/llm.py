"""Ollama sohbet adaptörü ve yaklaşık bağlam denetimi."""
import math,time
import httpx
import ollama
from .config import OLLAMA_HOST, LLM_MODEL, GENERATION_PARAMETERS

class OllamaConnectionError(RuntimeError): pass
class ContextLimitError(ValueError): pass

class OllamaLLM:
    def __init__(self, model=LLM_MODEL, host=OLLAMA_HOST, parameters=None, client=None, keep_alive=None, strict_context=False, chars_per_token=2):
        self.model=model; self.parameters=dict(GENERATION_PARAMETERS if parameters is None else parameters)
        self.client=client or ollama.Client(host=host)
        self.keep_alive=keep_alive
        self.strict_context=strict_context
        self.chars_per_token=chars_per_token
    def estimate_context(self,messages):
        # Heuristic, NOT Llama's tokenizer: conservative character estimate plus chat overhead.
        chars=sum(len(x['content']) for x in messages)
        estimate=sum(len(x['content'].encode('utf-8')) for x in messages)+512 if self.strict_context else math.ceil(chars/self.chars_per_token)+128
        budget=self.parameters['num_ctx']-self.parameters['num_predict']
        method='UTF-8 bayt sayısı + 512 güvenlik payı; kesin tokenizer ölçümü değildir' if self.strict_context else f'karakter/{self.chars_per_token} + 128; yaklaşık, Llama token sayısı değildir'
        result={'estimated_prompt_tokens':estimate,'prompt_budget':budget,'method':method,'exact':False}
        if estimate>budget:
            raise ContextLimitError(f'Bağlam ön kontrolü ({estimate}) giriş bütçesini ({budget}) aşıyor; daha kısa kaynak seçimi veya daha büyük context window gerekli. Kaynak metinleri kesilmedi; hesap kesin token sayısı değildir.')
        if self.strict_context:
            raise ContextLimitError('Düşük Bellek Modunda kesin Llama token sayımı ve kesmeyi engelleyen sunucu kontrolü doğrulanmadı; kaynak bütünlüğünü korumak için üretim başlatılmadı.')
        return result
    def generate(self,messages, output_schema=None):
        estimate=self.estimate_context(messages)
        start=time.perf_counter()
        try:
            kwargs={'model':self.model,'messages':messages,'options':self.parameters,'stream':False}
            if output_schema is not None: kwargs['format']=output_schema
            if self.keep_alive is not None: kwargs['keep_alive']=self.keep_alive
            response=self.client.chat(**kwargs)
        except (httpx.ConnectError,httpx.TimeoutException,ConnectionError) as exc:
            raise OllamaConnectionError('Ollama yerel servisine bağlanılamadı; uygulamanın çalıştığını ve 127.0.0.1:11434 adresini kontrol edin.') from exc
        except ollama.ResponseError as exc:
            raise OllamaConnectionError(f'Ollama isteği başarısız: {exc}') from exc
        latency=(time.perf_counter()-start)*1000
        return {'answer':response.message.content or '', 'latency_ms':latency,'prompt_eval_count':response.prompt_eval_count,
                'eval_count':response.eval_count,'context_estimate':estimate,'done_reason':getattr(response,'done_reason',None),
                'load_duration_ns':getattr(response,'load_duration',None),'eval_duration_ns':getattr(response,'eval_duration',None),
                'total_duration_ns':getattr(response,'total_duration',None)}
