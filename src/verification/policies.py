from .schemas import ClaimVerification,VerificationStatus

def unverified(claim,source):
    return ClaimVerification(claim,source['source_id'],source['text'],source['pdf_page'],source.get('printed_page'),VerificationStatus.NOT_VERIFIED,'Henüz anlamsal doğrulama yapılmadı.','','')

def find_source(source_id,sources):
    matches=[x for x in sources if x.get('source_id')==source_id]
    if len(matches)!=1: raise ValueError('Kaynak kimliği tek bir bağlam parçasıyla eşleşmeli.')
    return matches[0]

def summarize_sources(results):
    decisions={r.get('decision') for r in results}
    if 'SUPPORTED' in decisions and 'CONTRADICTED' in decisions:
        return {'status':'NOT_VERIFIED','reason':'Kaynaklar arasında destek ve çelişki birlikte bulundu; insan incelemesi gerekir.'}
    if any(d in ('ERROR','UNAVAILABLE','NOT_VERIFIED') for d in decisions):
        return {'status':'NOT_VERIFIED','reason':'Eksik veya belirsiz kaynak sonucu; insan incelemesi gerekir.'}
    return {'status':'NOT_VERIFIED','reason':'Kaynak başına NLI sonuçları ayrı sunulur; birleşik olgusal doğrulama yapılmadı.'}
