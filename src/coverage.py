"""Karşılaştırma sorularında iki tarafın da seçilen kaynaklarda geçtiğini denetler.

Sözcük düzeyinde dar bir kontroldür: kavramın geçmesi cevabın doğru olduğunu göstermez,
ama kaynakta hiç geçmeyen bir taraf için modelin atıf vermesini engeller.
"""
import re

_COMPARISON = re.compile(r'\b(?:difference|distinction)\s+between\s+(?:an?\s+|the\s+)?(.+?)\s+and\s+(?:an?\s+|the\s+)?(.+?)'
                         r'(?=\s+(?:in|within|for|according)\b|[?.]|$)', re.I)


def missing_concepts(english_query, sources):
    match = _COMPARISON.search(english_query)
    if not match:
        return []
    text = ' '.join(c['text'] for c in sources).lower()
    # Son sözcük kavramın çekirdeğidir: "aviation safety" -> "safety".
    return [side for side in match.groups() if not re.search(r'\b' + re.escape(side.split()[-1].lower()), text)]
