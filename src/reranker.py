"""İsteğe bağlı BGE CrossEncoder: yalnızca verilen adayları yeniden sıralar."""
import math
import platform
import re
import subprocess
import time
from .config import RERANKER_MODEL, BGE_RERANKER_MODEL

MODEL_NAME=RERANKER_MODEL
DEFAULT_BATCH_SIZE=1
MIN_FREE_PERCENT=20
# Bu seviyenin altında swap hareketi olmasa da model yüklenmez.
CRITICAL_FREE_PERCENT=10
MAX_ACTIVE_SWAP_BYTES_PER_SECOND=4 * 1024**2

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

def memory_snapshot():
    if platform.system()!='Darwin': return None
    try:
        vm=subprocess.run(['vm_stat'],capture_output=True,text=True,check=True).stdout
        pressure=subprocess.run(['memory_pressure'],capture_output=True,text=True,check=True).stdout
        page_size=int(re.search(r'page size of (\d+) bytes',vm).group(1))
        ins=int(re.search(r'^Swapins:\s*(\d+)',vm,re.M).group(1))
        outs=int(re.search(r'^Swapouts:\s*(\d+)',vm,re.M).group(1))
        free=int(re.search(r'System-wide memory free percentage:\s*(\d+)%',pressure).group(1))
        return {'time':time.monotonic(),'page_size':page_size,'swapins':ins,'swapouts':outs,'free_percent':free}
    except (OSError,subprocess.CalledProcessError,AttributeError,ValueError) as exc:
        raise MemorySafetyError('Güncel bellek baskısı veya swap hareketi okunamadı; işlem durduruldu.') from exc

def ensure_memory_safe():
    previous=memory_snapshot()
    if previous is None: return
    high=0; high_in=0; high_out=0; low=0; critical=0
    for _ in range(3):
        time.sleep(1)
        after=memory_snapshot(); elapsed=max(after['time']-previous['time'],0.001)
        swap_in=max(0,after['swapins']-previous['swapins'])*after['page_size']/elapsed
        swap_out=max(0,after['swapouts']-previous['swapouts'])*after['page_size']/elapsed
        high+=int(swap_in+swap_out>=MAX_ACTIVE_SWAP_BYTES_PER_SECOND)
        high_in+=int(swap_in>=MAX_ACTIVE_SWAP_BYTES_PER_SECOND)
        high_out+=int(swap_out>=MAX_ACTIVE_SWAP_BYTES_PER_SECOND)
        low+=int(after['free_percent']<MIN_FREE_PERCENT)
        critical+=int(after['free_percent']<CRITICAL_FREE_PERCENT)
        previous=after
    # Boş bellek yeterliyken görülen swap hareketi (eski sayfaların geri okunması) tek başına engel değildir.
    if (high>=2 and low>=2) or critical>=2:
        raise MemorySafetyError(f"Sürekli bellek baskısı: düşük bellek {low}/3; yüksek toplam swap {high}/3 (giriş {high_in}/3, çıkış {high_out}/3); işlem durduruldu.")

class BGEReranker:
    def __init__(self, batch_size=DEFAULT_BATCH_SIZE, loader=None, device=None, memory_check=ensure_memory_safe, local_files_only=False, model_name=None):
        import torch
        self.torch=torch; self.batch_size=batch_size; self.memory_check=memory_check
        if batch_size < 1: raise ValueError('batch_size pozitif olmalı')
        self.device=device or 'cpu'; self.model_name=model_name or RERANKER_MODEL
        self.memory_check()
        if loader is None:
            from sentence_transformers import CrossEncoder
            loader=CrossEncoder
        self._loader=loader; start=time.perf_counter()
        try:
            self.model=loader(self.model_name,device=self.device,trust_remote_code=False,local_files_only=local_files_only)
        except Exception as exc:
            if isinstance(exc, torch.OutOfMemoryError) or 'out of memory' in str(exc).lower():
                raise MemorySafetyError('Model yüklenirken bellek yetersizliği; işlem durduruldu.') from exc
            if self.device != 'mps' or not isinstance(exc,(RuntimeError,NotImplementedError)):
                raise RerankerLoadError(f'Reranker yüklenemedi: {exc}') from exc
            self.memory_check(); self.device='cpu'
            try: self.model=loader(self.model_name,device='cpu',trust_remote_code=False,local_files_only=local_files_only)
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
                with self.torch.inference_mode():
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
