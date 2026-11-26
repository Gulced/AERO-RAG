"""Yalnız önceden indirilmiş resmî model; yükleme yalnız worker sürecinde."""
import time
from .policies import decide
MODEL='meta-llama/Llama-Prompt-Guard-2-86M'
MAX_TOKENS=512

def scan(texts,review_threshold=0.5,block_threshold=0.8):
    import torch
    from transformers import AutoTokenizer,AutoModelForSequenceClassification
    start=time.perf_counter()
    tok=AutoTokenizer.from_pretrained(MODEL,local_files_only=True,trust_remote_code=False)
    model=AutoModelForSequenceClassification.from_pretrained(MODEL,local_files_only=True,trust_remote_code=False).to('cpu').eval()
    labels={int(k):str(v).upper() for k,v in model.config.id2label.items()}
    if set(labels.values())!={'BENIGN','MALICIOUS'} or len(labels)!=2: raise ValueError('Resmî sınıf eşleştirmesi doğrulanamadı.')
    bad=next(k for k,v in labels.items() if v=='MALICIOUS')
    capacity=MAX_TOKENS-tok.num_special_tokens_to_add(pair=False)
    if capacity<1: raise ValueError('Tokenizer sınırı doğrulanamadı.')
    results=[]
    for item in texts:
        text=item['text']
        if not isinstance(text,str) or not text.strip(): raise ValueError('Boş veya geçersiz güvenlik girdisi.')
        ids=tok(text,add_special_tokens=False,truncation=False)['input_ids']
        if not ids: raise ValueError('Girdi tokenleştirilemedi.')
        scores=[]
        for offset in range(0,len(ids),capacity):
            data=tok.prepare_for_model(ids[offset:offset+capacity],add_special_tokens=True,return_tensors='pt',truncation=False)
            if data['input_ids'].shape[-1]>MAX_TOKENS: raise ValueError('Tarama penceresi sınırı aşıyor.')
            with torch.inference_mode(): probs=torch.softmax(model(**data).logits,dim=-1)[0]
            scores.append(float(probs[bad].item()))
        score=max(scores)
        results.append({'source_id':item.get('source_id'),'model_label':'MALICIOUS' if score>=0.5 else 'BENIGN','malicious_score':score,'window_count':len(scores),'decision':decide(score,review_threshold,block_threshold)})
    return {'items':results,'elapsed_seconds':time.perf_counter()-start,'label_mapping':labels,'model':MODEL,'thresholds':{'review':review_threshold,'block':block_threshold}}
