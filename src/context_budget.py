"""Saf bağlam bütçesi planlayıcısı: tokenizer/model yüklemez, kaynakları kesmez."""
from dataclasses import dataclass
from typing import Callable, Sequence

class BudgetError(ValueError): pass

@dataclass(frozen=True)
class BudgetPlan:
    messages: list
    selected: list
    excluded: list
    prompt_tokens: int
    prompt_budget: int
    reserve_tokens: int
    safety_margin: int


def plan_context(question: str, chunks: Sequence[dict], render: Callable, count_rendered: Callable,
                 num_ctx: int = 2048, num_predict: int = 256, safety_margin: int = 128,
                 require_source: bool = True) -> BudgetPlan:
    """count_rendered, tam chat şablonu ve özel tokenleri saymalıdır; doğrulama çağırana aittir."""
    if not question.strip(): raise BudgetError('Soru boş olamaz.')
    if num_ctx <= 0 or num_predict < 0 or safety_margin < 0: raise BudgetError('Geçersiz bağlam bütçesi.')
    limit=num_ctx-num_predict-safety_margin
    if limit <= 0: raise BudgetError('Çıktı ve güvenlik payı bağlam penceresini dolduruyor.')
    selected=[dict(chunk) for chunk in chunks]
    if require_source and not any(isinstance(c.get('text'),str) and c['text'].strip() for c in selected):
        raise BudgetError('En az bir anlamlı kaynak gerekli.')
    excluded=[]
    while True:
        messages=render(question,selected)
        count=count_rendered(messages)
        if not isinstance(count,int) or isinstance(count,bool) or count < 0: raise BudgetError('Geçersiz token sayısı.')
        if count <= limit:
            if require_source and not any(isinstance(c.get('text'),str) and c['text'].strip() for c in selected):
                raise BudgetError('Bağlama en az bir anlamlı kaynak sığmıyor; daha kısa kaynak veya büyük context window gerekli.')
            return BudgetPlan(messages,selected,excluded,count,limit,num_predict,safety_margin)
        if not selected:
            raise BudgetError('Sistem mesajı ve soru bütçeye sığmıyor; daha büyük context window gerekli.')
        removed=selected.pop()
        excluded.append({'source':removed,'reason':'Kaynak bütçeye sığmadığı için düşük öncelikten başlayarak bütün olarak çıkarıldı.'})


def prepare_low_memory_context(question, chunks, count_rendered, *, structured=False):
    """Backend için hazırlanmış köprü; sayacın yerel Ollama şablonuyla eşleşmesi doğrulanmalıdır."""
    if structured:
        from .structured import messages_for
        render=lambda q,c: messages_for(q,'rag',c,'improved')
    else:
        from .prompts import rag_messages
        render=rag_messages
    return plan_context(question,chunks,render,count_rendered)
