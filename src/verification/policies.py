from .schemas import ClaimVerification,VerificationStatus

def unverified(claim,source):
    return ClaimVerification(claim,source['source_id'],source['text'],source['pdf_page'],source.get('printed_page'),VerificationStatus.NOT_VERIFIED,'Henüz anlamsal doğrulama yapılmadı.','','')

def find_source(source_id,sources):
    matches=[x for x in sources if x.get('source_id')==source_id]
    if len(matches)!=1: raise ValueError('Kaynak kimliği tek bir bağlam parçasıyla eşleşmeli.')
    return matches[0]
