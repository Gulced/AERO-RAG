"""Yalnız önceden indirilmiş resmî model; yükleme yalnız worker sürecinde."""
import time
from .policies import decide
MODEL='meta-llama/Llama-Prompt-Guard-2-86M'
REVISION='a8ded8e697ce7c355e395a0df51f94adb4a2fd27'
MAX_TOKENS=512

def scan(texts,review_threshold=0.5,block_threshold=0.8):
    import torch
    from transformers import AutoTokenizer,AutoModelForSequenceClassification
    start=time.perf_counter()
    tok=AutoTokenizer.from_pretrained(MODEL,revision=REVISION,local_files_only=True,trust_remote_code=False)
    model=AutoModelForSequenceClassification.from_pretrained(MODEL,revision=REVISION,local_files_only=True,trust_remote_code=False).to('cpu').eval()
    load_seconds=time.perf_counter()-start
    labels={int(k):str(v).upper() for k,v in model.config.id2label.items()}
    # Meta's published 86M config omits id2label; the official PromptGuard
    # utility uses the final binary logit as the jailbreak/malicious score.
    if labels=={0:'LABEL_0',1:'LABEL_1'}:
        labels={0:'BENIGN',1:'MALICIOUS'}
    if set(labels.values())!={'BENIGN','MALICIOUS'} or len(labels)!=2: raise ValueError('Resmî sınıf eşleştirmesi doğrulanamadı.')
    bad=next(k for k,v in labels.items() if v=='MALICIOUS')
    capacity=MAX_TOKENS-tok.num_special_tokens_to_add(pair=False)
    if capacity<1: raise ValueError('Tokenizer sınırı doğrulanamadı.')
    probe=tok('AERO',add_special_tokens=False,truncation=False)['input_ids']
    if tok('AERO',add_special_tokens=True,truncation=False)['input_ids'] != [tok.cls_token_id,*probe,tok.sep_token_id]:
        raise ValueError('Tokenizer özel token düzeni doğrulanamadı.')
    results=[]
    for item in texts:
        item_started=time.perf_counter()
        text=item['text']
        if not isinstance(text,str) or not text.strip(): raise ValueError('Boş veya geçersiz güvenlik girdisi.')
        ids=tok(text,add_special_tokens=False,truncation=False)['input_ids']
        if not ids: raise ValueError('Girdi tokenleştirilemedi.')
        scores=[]
        for offset in range(0,len(ids),capacity):
            window=[tok.cls_token_id,*ids[offset:offset+capacity],tok.sep_token_id]
            data={'input_ids':torch.tensor([window]),'attention_mask':torch.ones((1,len(window)),dtype=torch.long)}
            if data['input_ids'].shape[-1]>MAX_TOKENS: raise ValueError('Tarama penceresi sınırı aşıyor.')
            with torch.inference_mode(): probs=torch.softmax(model(**data).logits,dim=-1)[0]
            scores.append(float(probs[bad].item()))
        score=max(scores)
        results.append({'source_id':item.get('source_id'),'model_label':'MALICIOUS' if score>=0.5 else 'BENIGN','malicious_score':score,'window_count':len(scores),'decision':decide(score,review_threshold,block_threshold),'elapsed_seconds':time.perf_counter()-item_started})
    return {'items':results,'elapsed_seconds':time.perf_counter()-start,'load_seconds':load_seconds,'total_parameters':sum(p.numel() for p in model.parameters()),'architecture':type(model).__name__,'tokenizer':type(tok).__name__,'tokenizer_vocab_size':len(tok),'token_limit':MAX_TOKENS,'label_mapping':labels,'model':MODEL,'thresholds':{'review':review_threshold,'block':block_threshold}}
