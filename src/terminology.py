"""Küçük modelin sık yaptığı emniyet/güvenlik karışıklığını düzeltir.

Yalnız soru security/güvenlik kavramını sormuyorsa uygulanır. İki sözcüğün ek uyumu
aynı olduğundan kök değişimi Türkçe ekleri bozmaz (güvenliği -> emniyeti).
"""
import re

_SAFETY_AS_SECURITY = re.compile(r'\b([Gg])üvenli(?:k|ğ)')


def asks_about_security(question, english_query=''):
    return 'güvenlik' in question.lower() or 'security' in (question + ' ' + english_query).lower()


def fix_safety_terms(text):
    return _SAFETY_AS_SECURITY.sub(lambda m: 'Emniyet' if m.group(1) == 'G' else 'emniyet', text)
