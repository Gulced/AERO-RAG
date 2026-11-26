from dataclasses import dataclass
from enum import Enum

class VerificationStatus(str,Enum):
    SUPPORTED='SUPPORTED'
    CONTRADICTED='CONTRADICTED'
    INSUFFICIENT_EVIDENCE='INSUFFICIENT_EVIDENCE'
    NOT_VERIFIED='NOT_VERIFIED'
    ERROR='ERROR'
    UNAVAILABLE='UNAVAILABLE'

@dataclass(frozen=True)
class ClaimVerification:
    claim: str
    source_id: str
    source_text: str
    pdf_page: int
    printed_page: str|None
    status: VerificationStatus
    rationale: str
    verifier: str
    method: str
    def __post_init__(self):
        if not isinstance(self.status,VerificationStatus): raise ValueError('Geçersiz doğrulama durumu')
        if not self.claim.strip() or not self.source_id.strip() or not self.source_text.strip(): raise ValueError('İddia ve kaynak zorunludur')
        if not isinstance(self.pdf_page,int) or self.pdf_page<1: raise ValueError('Geçersiz PDF sayfası')
        if self.status in (VerificationStatus.SUPPORTED,VerificationStatus.CONTRADICTED,VerificationStatus.INSUFFICIENT_EVIDENCE) and not all(x.strip() for x in (self.rationale,self.verifier,self.method)): raise ValueError('Değerlendirici, yöntem ve gerekçe gerekli')
