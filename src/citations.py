"""Kimlik eşleşmesi; iddia-kaynak anlamsal doğrulaması değildir."""
import re
from .prompts import INSUFFICIENT

_PATTERN=re.compile(r'\[\s*S\d+(?:\s*[,;]\s*S\d+)*\s*\]',re.IGNORECASE)
def validate_citations(answer, selected):
    available={c['source_id']:c for c in selected}
    found=list(dict.fromkeys(x.upper() for group in _PATTERN.findall(answer) for x in re.findall(r'S\d+',group,re.IGNORECASE)))
    invalid=[x for x in found if x not in available]
    citations=[]
    for key in found:
        if key in available:
            c=available[key]
            citations.append({'source_id':key,'document_title':c['document_title'],'pdf_page':c['pdf_page'],
                              'printed_page':c['printed_page'],'chunk_id':c['chunk_id'],'source_url':c['source_url']})
    if invalid: status='invalid_ids'
    elif citations: status='valid_ids_only'
    elif INSUFFICIENT in answer: status='insufficient_evidence'
    else: status='no_citations'
    return citations,invalid,status
