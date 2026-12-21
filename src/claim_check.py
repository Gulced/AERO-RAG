"""İsteğe bağlı anlamsal kontrol: atıf yapılan İngilizce kaynak, İngilizce iddiayı destekliyor mu?

Küçük bir NLI modelinin tahminidir; insan doğrulamasının yerini tutmaz.
"""
_PRIORITY = {'SUPPORTED': 3, 'CONTRADICTED': 2, 'INSUFFICIENT_EVIDENCE': 1, 'NOT_VERIFIED': 0}


def check_claims(english_claims, claims, sources, scan=None):
    """Her iddiayı atıf yaptığı parçalarla karşılaştırır; en güçlü destek raporlanır."""
    if scan is None:
        from .verification.nli_verifier import scan
    available = {c['source_id']: c for c in sources}
    pairs = [{'id': f'{index}:{ident}', 'premise': available[ident]['text'], 'hypothesis': text}
             for index, (text, claim) in enumerate(zip(english_claims, claims))
             for ident in claim['source_ids'] if ident in available]
    rows = []
    for pair in pairs:
        try:
            rows.extend(scan([pair])['items'])
        except ValueError:
            # Token sınırını aşan parça kesilmez; o çift doğrulanmamış sayılır.
            rows.append({'id': pair['id'], 'decision': 'NOT_VERIFIED', 'score': 0.0})
    results = []
    for index, text in enumerate(english_claims[:len(claims)]):
        found = [r for r in rows if r['id'].split(':')[0] == str(index)]
        best = max(found, key=lambda r: (_PRIORITY[r['decision']], r['score']), default=None)
        results.append({'english_claim': text,
                        'decision': best['decision'] if best else 'NOT_VERIFIED',
                        'source_id': best['id'].split(':')[1] if best else None,
                        'score': best['score'] if best else 0.0})
    return results
