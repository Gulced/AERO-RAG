"""Kontrollü geliştirme deneyi; önceki ham deneyi yalnızca okur."""
import json,re,statistics
from pathlib import Path
from datetime import datetime,timezone
from src.config import ROOT, GENERATION_PARAMETERS
from src.llm import OllamaLLM
from src.structured import generate_structured

OLD=ROOT/'results/generation_smoke_test.json'
OUT=ROOT/'results/generation_improvement_test.json'

def repeated_sentences(text):
    sentences=[re.sub(r'\s+',' ',x.strip()).casefold() for x in re.split(r'(?<=[.!?])\s+',text) if len(x.strip())>=20]
    return len(sentences)-len(set(sentences))

def run():
    originals=json.loads(OLD.read_text(encoding='utf-8'))
    experiment={'created_at':datetime.now(timezone.utc).isoformat(),'purpose':'geliştirme testi; bağımsız değerlendirme değil',
        'design':{'A':'Önceki serbest metin deneyi; eski çalışmadan aynen alınır','B':'Eski prompt + zorunlu JSON ve şema',
                  'C':'Ortak kısa prompt + aynı JSON şeması','D':'C ile aynı, yalnız repeat_penalty=1.15'},
        'notes':['A önceki çalışmadan alınmıştır; koşullar zaman ve yük bakımından eş zamanlı değildir.',
                 'B ve C parametreleri eski deneyle aynıdır; repeat_penalty gönderilmemiştir. D yalnızca 1.15 ekler.',
                 'Aynı 7 soru ve önceki RAG sonuçlarındaki aynı ilk üç kaynak kullanılır.','Atıf kimliği eşleşmesi anlamsal doğrulama değildir.',
                 'Tekrar ölçümü birebir yinelenen uzun cümleleri sayar; tüm anlamsal tekrarları yakalamaz.'], 'runs':[]}
    if OUT.exists():
        experiment=json.loads(OUT.read_text(encoding='utf-8'))
    else:
        for old in originals:
            experiment['runs'].append({'variant':'A','question':old['question'],'mode':old['mode'],'previous_record':old,
                                       'repeated_sentence_count':repeated_sentences(old.get('answer','')),
                                       'token_limit_reached':old.get('eval_count',0)>=old.get('generation_parameters',{}).get('num_predict',512)})
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(experiment,ensure_ascii=False,indent=2)+'\n')
    for variant,prompt,penalty in [('B','old',None),('C','improved',None),('D','improved',1.15)]:
        params=dict(GENERATION_PARAMETERS)
        if penalty is not None: params['repeat_penalty']=penalty
        llm=OllamaLLM(parameters=params)
        for old in originals:
            mode=old['mode']; q=old['question']; selected=old.get('selected_chunks',[])
            if any(r['variant']==variant and r['question']==q and r['mode']==mode and 'error' not in r for r in experiment['runs']): continue
            record={'variant':variant,'question':q,'mode':mode,'model':llm.model,'parameters':params,'selected_chunks':selected}
            print(variant,mode,q,flush=True)
            try:
                record.update(generate_structured(llm,q,mode,selected,prompt))
                record['repeated_sentence_count']=repeated_sentences(record['raw_output'] or '')
                record['token_limit_reached']=record.get('done_reason')=='length' or (record.get('eval_count') or 0)>=params['num_predict']
            except Exception as exc: record['error']=f'{type(exc).__name__}: {exc}'
            experiment['runs'].append(record)
            OUT.write_text(json.dumps(experiment,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
            print('Tamamlanan:',len(experiment['runs'])-len(originals),'/42',flush=True)
if __name__=='__main__': run()
