"""Ham yanıtları değiştirmeden basit, açıkça sınırlı nitel işaretler ekler."""
import json,re,unicodedata
from collections import Counter
from pathlib import Path
from src.config import ROOT

p=ROOT/'results/generation_improvement_test.json'
doc=json.loads(p.read_text(encoding='utf-8'))
for r in doc['runs']:
    if 'error' in r:
        r['quality_observation']={'review':'Üretim sonrası doğrulama hatası; ham model cevabı bu denemede korunamadı.','semantic_accuracy':'incelenemedi'}
        continue
    old=r.get('previous_record',{})
    raw=old.get('answer','') if r['variant']=='A' else r.get('raw_output','') or ''
    validation=r.get('validation',{})
    data=validation.get('data')
    text=' '.join(str(c.get('text','')) for c in data.get('claims',[]) if isinstance(c,dict)) if isinstance(data,dict) and isinstance(data.get('claims'),list) else raw
    words=re.findall(r'[^\W\d_]+',text.lower(),re.UNICODE)
    english={'safety','security','risk','management','system','the','and','aviation','human','factors','decision','process','behavior','pilot','training'}
    english_hits=sorted(set(words)&english)
    repeated_ngrams=Counter(tuple(words[i:i+5]) for i in range(max(0,len(words)-4)))
    ngram_repeats=sum(n-1 for n in repeated_ngrams.values() if n>1)
    claims=data.get('claims',[]) if isinstance(data,dict) else []
    echoed=[]
    if isinstance(claims,list):
        for i,c in enumerate(claims):
            if not isinstance(c,dict) or not isinstance(c.get('text'),str): continue
            t=c['text'].strip(); q=r['question'].strip()
            if t.endswith('?') or t.casefold().rstrip('?.!')==q.casefold().rstrip('?.!'): echoed.append(i)
    observations=[]
    if english_hits: observations.append('İngilizce sözcük veya teknik terimler görüldü: '+', '.join(english_hits[:8]))
    if echoed: observations.append('Soru biçiminde iddia var; cevap olup olmadığı gözden geçirilmeli.')
    if r.get('token_limit_reached'): observations.append('Üretim token sınırına ulaştı; çıktı kesilmiş olabilir.')
    if r['variant']!='A' and not validation.get('json_valid',False): observations.append('JSON ayrıştırılamadı; dil incelemesi kısmi ham metne dayanır.')
    if not observations: observations.append('Bu basit taramada belirgin dil işareti bulunmadı; Türkçe kalitesi doğrulanmadı.')
    r['quality_observation']={'language_note':' '.join(observations),'english_term_hits':english_hits,'question_like_claim_indexes':echoed,
                              'repeated_five_word_sequences':ngram_repeats,'method':'Basit otomatik sözcük taraması; nitel insan değerlendirmesinin veya anlamsal doğruluk testinin yerine geçmez.',
                              'semantic_accuracy':'değerlendirilmedi'}
    if r['variant']!='A':
        r['citation_measurement']={'schema_valid':validation['schema_valid'],'valid_source_ids':[c['source_id'] for c in validation['citations']],
            'missing_source_claims':validation['missing_source_claims'],'invalid_source_ids':validation['invalid_source_ids'],
            'assessable':validation['json_valid'],'note':'Geçerli kimlik, iddianın kaynak tarafından desteklendiğini göstermez.'}
    else:
        r['citation_measurement']={'valid_source_ids':[c['source_id'] for c in old.get('citations',[])],
             'invalid_source_ids':old.get('invalid_citations',[]),'status':old.get('citation_validation_status'),
             'note':'Önceki serbest metin kimlik kontrolü; anlamsal doğrulama yok.'}
doc['quality_note']='Her kayıt için otomatik dil/tekrar işaretleri eklendi; bu işaretler insan değerlendirmesi veya cevap doğruluğu değildir.'
p.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
