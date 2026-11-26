"""Token sınırlarını ve sayfa kaynaklarını koruyan chunk oluşturucu."""
import hashlib
import re
from .config import CHUNK_SIZE, CHUNK_OVERLAP

def make_chunks(page, tokenizer, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP, max_length=None):
    if not 0 <= overlap < chunk_size:
        raise ValueError('overlap chunk_size değerinden küçük olmalı')
    if not page.text:
        return []
    encoded=tokenizer(page.text, add_special_tokens=False, return_offsets_mapping=True, truncation=False)
    offsets=encoded['offset_mapping']
    # Account for the E5 prefix and special tokens in the actual final encoding.
    limit=max_length or tokenizer.model_max_length
    output=[]; start=0
    while start < len(offsets):
        end=min(start+chunk_size,len(offsets))
        if end < len(offsets):
            # Prefer a sentence/paragraph break without producing very short chunks.
            lower=start+max(overlap+1, chunk_size//2)
            boundaries=[k for k in range(lower,end+1) if re.search(r'(?:[.!?]\s|\n)',page.text[offsets[k-1][1]:offsets[k][0]+1])]
            if boundaries: end=boundaries[-1]
        while end > start:
            text=page.text[offsets[start][0]:offsets[end-1][1]].strip()
            n=len(tokenizer('passage: '+text,add_special_tokens=True,truncation=False)['input_ids'])
            body_count=len(tokenizer(text,add_special_tokens=False,truncation=False)['input_ids'])
            if n <= limit and body_count <= chunk_size: break
            end-=1
        if end <= start or (end < len(offsets) and end-start <= overlap):
            raise ValueError('Token sınırı ve overlap birlikte karşılanamıyor')
        idx=len(output)
        key=f'{page.document_id}\0{page.pdf_page}\0{idx}\0{text}'
        ident=hashlib.sha256(key.encode()).hexdigest()
        metadata={'chunk_id':ident,'document_id':page.document_id,'document_title':page.document_title,'filename':page.filename,'pdf_page':page.pdf_page,'printed_page':page.printed_page,'chunk_index':idx,'source_url':page.source_url,'token_count':n,'has_visual_content':page.has_visual_content}
        output.append((ident,text,metadata))
        if end == len(offsets): break
        start=end-overlap
    return output
