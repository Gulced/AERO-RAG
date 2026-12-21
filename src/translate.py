"""İngilizce taslağı Türkçeye çevirir. Çeviri bozulursa İngilizce metin korunur."""
import json
import re

GLOSSARY = ('safety=emniyet (never güvenlik), security=güvenlik, hazard=tehlike, risk=risk, likelihood=olasılık, '
            'severity=şiddet, mitigation=azaltma, safety policy=emniyet politikası, '
            'safety risk management=emniyet riski yönetimi, safety assurance=emniyet güvencesi, '
            'safety promotion=emniyetin teşviki, accountable executive=sorumlu yönetici, aviation organization=havacılık kuruluşu, '
            'air carrier certificate holder=hava taşıyıcı sertifikası sahibi, incident=olay, accident=kaza, '
            'fatigue=yorgunluk, checklist=kontrol listesi, hazardous attitude=tehlikeli tutum, '
            'external pressure=dış baskı, communicate=duyurmak, implement=uygulamak, risk assessment matrix=risk değerlendirme matrisi, '
            'risk mitigation=risk azaltma, crew=ekip, confidential=gizli, antidote=panzehir, anti-authority=otorite karşıtlığı, '
            'impulsivity=dürtüsellik, invulnerability=yenilmezlik (bana bir şey olmaz), resignation=teslimiyet, '
            'promote confidence=güven sağlamak, emergency response plan=acil durum müdahale planı, key personnel=kilit personel, '
            'hazard bucket=tehlike grubu, preflight=uçuş öncesi, postflight=uçuş sonrası, risk controls=risk kontrolleri, voluntary=gönüllü, '
            'refers to=ifade eder, must=zorundadır, should=-meli/-malı, may=-ebilir')
SYSTEM = ('You are a professional English-to-Turkish aviation translator. Translate each numbered item into natural, '
          'grammatical Türkiye Türkçesi. Keep abbreviations (SMS, PAVE, IMSAFE, CFIT), section numbers and names of '
          'regulations unchanged. Translate everything else; do not add or remove information, do not turn "may" into an obligation, '
          'never translate risk as tehlike, and do not copy the item numbers.\nGlossary: ' + GLOSSARY)


def _schema(count):
    return {'type': 'object', 'additionalProperties': False, 'required': ['translations'],
            'properties': {'translations': {'type': 'array', 'minItems': count, 'maxItems': count,
                                            'items': {'type': 'string'}}}}


def _plausible(source, target):
    # Tekrar döngüsü çeviriyi çok uzatır; yarıda kesilen dize ise çok kısaltır.
    return (isinstance(target, str) and bool(target.strip()) and len(target) <= 2.5 * len(source) + 80
            and (len(source) < 60 or len(target) >= 0.4 * len(source)))


# Çeviri içindeki çift tırnak JSON dizesini erken kapatabiliyor.
# 'promote confidence' modele 'emniyeti teşvik etmek' olarak çevriliyor.
_REWORD = re.compile(r'\bpromote confidence\b', re.IGNORECASE)
_QUOTES = str.maketrans({'"': "'", '“': "'", '”': "'"})


# Model, girdideki madde numaralarını çeviriye taşıyabiliyor.
_NUMBERING = re.compile(r'^\s*\{?\s*\d{1,2}[.)](?!\d)\s*\}?\s*')


def tidy(text):
    text = _NUMBERING.sub('', text.strip())
    if text.endswith('}') and '{' not in text:
        text = text[:-1]
    return text.strip()


def _request(llm, texts):
    numbered = '\n'.join(f'{i}. {_REWORD.sub("give confidence", t).translate(_QUOTES)}' for i, t in enumerate(texts, 1))
    response = llm.generate([{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': numbered}],
                            output_schema=_schema(len(texts)))
    try:
        items = json.loads(response['answer'])['translations']
    except (ValueError, KeyError, TypeError):
        items = []
    return (items if len(items) == len(texts) else [None] * len(texts)), response['latency_ms']


def translate(llm, texts):
    """(çeviriler, tamamı_çevrildi_mi, gecikme_ms) döndürür. Bozuk maddeler bir kez tek tek yeniden çevrilir."""
    if not texts:
        return [], True, 0.0
    items, latency = _request(llm, texts)
    output, complete = [], True
    for source, target in zip(texts, items):
        if not _plausible(source, target):
            (target,), extra = _request(llm, [source])
            latency += extra
        if _plausible(source, target):
            output.append(tidy(target))
        else:
            output.append(source)
            complete = False
    return output, complete, latency
