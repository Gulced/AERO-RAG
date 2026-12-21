"""Yerel NLI worker: öncül=İngilizce kaynak, hipotez=atomik iddia."""
import time
from functools import lru_cache
MODEL='MoritzLaurer/multilingual-MiniLMv2-L6-mnli-xnli'
REVISION='0a71e92a985b6e1ad1828cf67ce9c459639c1dca'
LABELS={'entailment':'SUPPORTED','contradiction':'CONTRADICTED','neutral':'INSUFFICIENT_EVIDENCE'}

def validate_claim(claim,question=None):
    if not isinstance(claim,str) or not claim.strip() or len(claim.strip())<4: raise ValueError('Anlamlı atomik iddia gerekli.')
    if claim.strip().endswith('?') or (question and claim.strip().casefold()==question.strip().casefold()): raise ValueError('Soru, doğrulanacak iddia değildir.')

@lru_cache(maxsize=1)
def _load():
    from transformers import AutoTokenizer,AutoModelForSequenceClassification
    tokenizer=AutoTokenizer.from_pretrained(MODEL,revision=REVISION,local_files_only=True,trust_remote_code=False)
    model=AutoModelForSequenceClassification.from_pretrained(MODEL,revision=REVISION,local_files_only=True,trust_remote_code=False).to('cpu').eval()
    return tokenizer,model

def scan(items,on_item=None):
    import torch
    started=time.perf_counter()
    tokenizer,model=_load()
    load_seconds=time.perf_counter()-started
    labels={int(k):str(v).lower() for k,v in model.config.id2label.items()}
    if set(labels.values())!=set(LABELS) or len(labels)!=3: raise ValueError('NLI sınıf eşleşmesi doğrulanamadı.')
    limit=min(tokenizer.model_max_length,model.config.max_position_embeddings-2)
    if limit<=0 or limit>512: raise ValueError('Tokenizer sınırı doğrulanamadı.')
    rows=[]
    for item in items:
        step=time.perf_counter();claim=item['hypothesis'];premise=item['premise'];validate_claim(claim,item.get('question'))
        if not isinstance(premise,str) or not premise.strip(): raise ValueError('Kaynak metni boş.')
        inputs=tokenizer(premise,claim,truncation=False,return_tensors='pt')
        if inputs['input_ids'].shape[-1]>limit: raise ValueError('Kaynak ve iddia token sınırını aşıyor; içerik kesilmedi.')
        with torch.inference_mode(): scores=torch.softmax(model(**inputs).logits[0],dim=-1)
        probabilities={labels[i]:float(scores[i].item()) for i in range(3)}
        ordered=sorted(probabilities,key=probabilities.get,reverse=True);label=ordered[0];score=probabilities[label]
        ambiguous=score<0.5 or score-probabilities[ordered[1]]<0.1
        rows.append({'id':item.get('id'),'nli_label':label,'probabilities':probabilities,'score':score,'decision':'NOT_VERIFIED' if ambiguous else LABELS[label],'ambiguity_rule':'geçici: skor <0,5 veya sınıflar arası fark <0,1','token_count':int(inputs['input_ids'].shape[-1]),'elapsed_seconds':time.perf_counter()-step})
        if on_item is not None: on_item(rows[-1],{'load_seconds':load_seconds,'worker_peak_rss_bytes':__import__('resource').getrusage(__import__('resource').RUSAGE_SELF).ru_maxrss})
    return {'model':MODEL,'revision':REVISION,'architecture':type(model).__name__,'tokenizer':type(tokenizer).__name__,'token_limit':limit,'label_mapping':labels,'total_parameters':sum(p.numel() for p in model.parameters()),'load_seconds':load_seconds,'elapsed_seconds':time.perf_counter()-started,'items':rows}
