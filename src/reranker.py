"""İsteğe bağlı BGE CrossEncoder: yalnızca verilen adayları yeniden sıralar."""
import math
import platform
import re
import subprocess
import time

MODEL_NAME='BAAI/bge-reranker-v2-m3'
DEFAULT_BATCH_SIZE=2
# Conservative stop threshold; this is used swap, not a measure of active swap rate.
MAX_SWAP_USED_BYTES=4 * 1024**3

class MemorySafetyError(RuntimeError): pass
class RerankerLoadError(RuntimeError): pass

def macos_swap_used():
    if platform.system()!='Darwin': return None
    try:
        out=subprocess.run(['sysctl','-n','vm.swapusage'],capture_output=True,text=True,check=True).stdout
    except (OSError,subprocess.CalledProcessError) as exc:
        raise MemorySafetyError('Swap durumu doğrulanamadı; model yüklemesi güvenlik için durduruldu.') from exc
    m=re.search(r'used\s*=\s*([\d.]+)([KMG])',out,re.I)
    if not m: raise MemorySafetyError('Swap çıktısı okunamadı; model yüklemesi durduruldu.')
    return int(float(m.group(1))*{'K':1024,'M':1024**2,'G':1024**3}[m.group(2).upper()])

def ensure_memory_safe():
    used=macos_swap_used()
    if used is not None and used >= MAX_SWAP_USED_BYTES:
        raise MemorySafetyError(f'Swap kullanımı {used/1024**3:.2f} GiB; model yüklemesi durduruldu (eşik {MAX_SWAP_USED_BYTES/1024**3:.0f} GiB).')

class BGEReranker:
    def __init__(self, batch_size=DEFAULT_BATCH_SIZE, loader=None, device=None, memory_check=ensure_memory_safe, local_files_only=False):
        import torch
        self.torch=torch; self.batch_size=batch_size; self.memory_check=memory_check
        if batch_size < 1: raise ValueError('batch_size pozitif olmalı')
        self.device=device or ('mps' if torch.backends.mps.is_available() else 'cpu')
        self.memory_check()
        if loader is None:
            from sentence_transformers import CrossEncoder
            loader=CrossEncoder
        self._loader=loader; start=time.perf_counter()
        try:
            self.model=loader(MODEL_NAME,device=self.device,trust_remote_code=False,local_files_only=local_files_only)
        except Exception as exc:
            if isinstance(exc, torch.OutOfMemoryError) or 'out of memory' in str(exc).lower():
                raise MemorySafetyError('Model yüklenirken bellek yetersizliği; işlem durduruldu.') from exc
            if self.device != 'mps' or not isinstance(exc,(RuntimeError,NotImplementedError)):
                raise RerankerLoadError(f'Reranker yüklenemedi: {exc}') from exc
            self.memory_check(); self.device='cpu'
            try: self.model=loader(MODEL_NAME,device='cpu',trust_remote_code=False,local_files_only=local_files_only)
            except Exception as fallback: raise RerankerLoadError(f'Reranker CPU üzerinde yüklenemedi: {fallback}') from fallback
        self.memory_check()
        self.load_seconds=time.perf_counter()-start
    def rerank(self,question,candidates):
        if not candidates: return []
        self.memory_check()
        pairs=[(question,c['text']) for c in candidates]
        def predict_batches():
            scores=[]
            for i in range(0,len(pairs),self.batch_size):
                self.memory_check()
                part=self.model.predict(pairs[i:i+self.batch_size],batch_size=self.batch_size,show_progress_bar=False,convert_to_numpy=True,activation_fn=self.torch.nn.Identity())
                self.memory_check()
                scores.extend(list(part))
            return scores
        try:
            scores=predict_batches()
        except Exception as exc:
            if isinstance(exc,MemorySafetyError): raise
            if isinstance(exc,self.torch.OutOfMemoryError) or 'out of memory' in str(exc).lower():
                raise MemorySafetyError('Reranking sırasında bellek yetersizliği; işlem durduruldu.') from exc
            if self.device!='mps' or not isinstance(exc,(RuntimeError,NotImplementedError)): raise
            self.memory_check(); self.device='cpu'; self.model.to('cpu')
            scores=predict_batches()
        scores=list(scores)
        if len(scores)!=len(candidates) or not all(math.isfinite(float(s)) for s in scores): raise ValueError('Geçersiz reranker skorları')
        ranked=[dict(c,original_rank=i+1,cosine_similarity=c['similarity'],reranker_score=float(score)) for i,(c,score) in enumerate(zip(candidates,scores))]
        ranked.sort(key=lambda c:(-c['reranker_score'],c['original_rank']))
        for i,c in enumerate(ranked,1): c['reranked_rank']=i
        return ranked
