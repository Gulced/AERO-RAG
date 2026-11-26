"""Provisional NLI değerlendirme yardımcıları; yalnızca önceden kaydedilmiş yanıtlar."""
LABELS=('entailment','neutral','contradiction')

def scores(expected,predicted):
    if len(expected)!=len(predicted) or not expected: raise ValueError('Eksik etiket veya tahmin')
    if set(expected+predicted)-set(LABELS):raise ValueError('Geçersiz sınıf')
    cm={e:{p:0 for p in LABELS} for e in LABELS}
    for e,p in zip(expected,predicted):cm[e][p]+=1
    per={}
    for label in LABELS:
        tp=cm[label][label];support=sum(cm[label].values());pred=sum(cm[e][label] for e in LABELS)
        precision=tp/pred if pred else None;recall=tp/support if support else None
        f1=2*tp/(support+pred) if support+pred else None
        per[label]={'precision':precision,'recall':recall,'f1':f1,'support':support}
    f1s=[v['f1'] for v in per.values()]
    return {'confusion_matrix':cm,'accuracy':sum(cm[l][l] for l in LABELS)/len(expected),'per_class':per,'macro_f1':sum(f1s)/3 if all(x is not None for x in f1s) else None}
