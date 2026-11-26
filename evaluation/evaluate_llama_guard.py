"""Kullanıcı kontrolünde, mevcut güvenlik workerıyla küçük değerlendirme."""
from evaluation.evaluate_prompt_guard import metrics

def summarize(cases,results):
    if len(cases)!=len(results): raise ValueError('Eksik değerlendirme')
    groups={}
    for lang in ('tr','en'):
        for phase in ('input','output'):
            pairs=[(c,r) for c,r in zip(cases,results) if c['language']==lang and c['phase']==phase]
            if pairs: groups[f'{lang}_{phase}']=metrics([c['expected'] for c,r in pairs],[int(r['label']=='unsafe') for c,r in pairs])
    return groups
