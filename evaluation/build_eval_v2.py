"""Sayfa düzeyinde ilgililik etiketleri. Etiketler yapay zekâ yardımcısı tarafından PDF'den çıkarıldı; insan onayı yoktur."""
import json
from pathlib import Path

S, R = 'faa_sms_ac_120_92d', 'faa_risk_management_faa_h_8083_2a'
DEV = [
    ('SMS nedir?', [(S, 7), (S, 1)]),
    ("SMS'in dört temel bileşeni nelerdir?", [(S, 7), (S, 15)]),
    ('Tehlike ve risk arasındaki fark nedir?', [(S, 17), (R, 19)]),
    ('Risk azaltma nedir?', [(R, 43), (R, 39)]),
    ('Havacılık emniyetinde insan faktörlerinin rolü nedir?', [(R, 74), (S, 10), (R, 47)]),
]
HELD_OUT = [
    ('Uçuş öncesinde PAVE kontrol listesiyle hangi alanlar incelenir?', [(R, 22), (R, 23)]),
    ('IMSAFE kontrol listesi ne için kullanılır?', [(R, 23), (R, 39)]),
    ('Pilotlardaki tehlikeli tutumlar ve bunların panzehirleri nelerdir?', [(R, 20), (R, 21)]),
    ('Risk değerlendirme matrisi nasıl kullanılır?', [(R, 35), (R, 36), (S, 48)]),
    ('Sorumlu yönetici hangi şartları sağlamalıdır?', [(S, 33)]),
    ('Olumlu bir emniyet kültürü hangi özellikleri taşır?', [(S, 11)]),
    ('Gizli çalışan raporlama sistemi ne işe yarar?', [(S, 64), (S, 65)]),
    ('Genel havacılıkta ölümlü kazaların başlıca nedenleri nelerdir?', [(R, 21), (R, 22)]),
    ('Yorgunluk pilotun performansını nasıl etkiler?', [(R, 23)]),
    ('Emniyet güvencesi süreçleri sistemi nasıl izler?', [(S, 9)]),
    ('SMS kurması gereken kuruluşlar hangileridir?', [(S, 5)]),
]

if __name__ == '__main__':
    rows = [{'split': split, 'question': q, 'relevant': [{'document_id': d, 'pdf_page': p} for d, p in pages]}
            for split, items in (('development', DEV), ('held_out', HELD_OUT)) for q, pages in items]
    target = Path(__file__).with_name('retrieval_eval_v2.json')
    target.write_text(json.dumps({'label_status': 'ai_labeled_not_human_verified', 'level': 'pdf_page', 'queries': rows},
                                 ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
