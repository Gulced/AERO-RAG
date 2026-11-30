"""Bu modül yalnız güvenlik izlemeli ayrı worker içinde ağırlıkları yükler."""
import time
from .checkpoint import MODEL,REVISION,PROMPT,page_metadata,load,save
from .schemas import VisualAnalysis

def execute(request):
    page=request['page'];m,path=page_metadata(page);state=load()
    existing=state['results'].get(str(page))
    if existing:
        if existing['image_sha256']!=m['image_sha256'] or existing['pdf_sha256']!=m['source_sha256']:raise ValueError('Görsel checkpoint özeti uyuşmuyor')
        return {'status':'cached','result':existing}
    import torch
    from transformers import AutoProcessor,AutoModelForImageTextToText
    start=time.perf_counter()
    processor=AutoProcessor.from_pretrained(MODEL,revision=REVISION,local_files_only=True,trust_remote_code=False,use_fast=False)
    model=AutoModelForImageTextToText.from_pretrained(MODEL,revision=REVISION,local_files_only=True,trust_remote_code=False).to('cpu').eval()
    loaded=time.perf_counter()
    messages=[{'role':'user','content':[{'type':'image','path':str(path)},{'type':'text','text':PROMPT}]}]
    inputs=processor.apply_chat_template(messages,add_generation_prompt=True,tokenize=True,return_dict=True,return_tensors='pt')
    with torch.inference_mode():generated=model.generate(**inputs,max_new_tokens=256,do_sample=False)
    description=processor.decode(generated[0][inputs['input_ids'].shape[-1]:],skip_special_tokens=True).strip()
    record=VisualAnalysis(MODEL,REVISION,m['document_id'],page,m['printed_page'],m['image_sha256'],m['source_sha256'],description,time.perf_counter()-start).as_dict()
    record['load_seconds']=loaded-start;record['total_parameters']=sum(p.numel() for p in model.parameters());record['analysis_status']='completed_unverified'
    state['results'][str(page)]=record;save(state)
    return {'status':'completed','result':record}
