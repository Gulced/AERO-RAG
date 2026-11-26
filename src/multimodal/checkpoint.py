"""Model, görsel ve kaynak hash'ine bağlı atomik checkpoint."""
import hashlib,json,os,tempfile
from pathlib import Path
from src.config import ROOT

MODEL='HuggingFaceTB/SmolVLM2-500M-Video-Instruct'
REVISION='4cde9d208e19519c36917aa170fffc7e381aa0ad'
PROMPT='Read the diagram title and visible text. Describe boxes, arrows, decisions and overall purpose. State uncertainty and do not invent details.'
OUTPUT=ROOT/'results/vlm_checkpoint_f2ee9ac.json'

def checksum(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def page_metadata(page):
    if page not in (116,117):raise ValueError('Bu aşamada yalnızca kayıtlı FAA sayfaları desteklenir.')
    records=json.loads((ROOT/'docs/pdf_visuals/metadata.json').read_text());m=next(x for x in records if x['pdf_page']==page)
    pdf=ROOT/'data/pdfs'/m['source_filename'];image=ROOT/'docs/pdf_visuals'/m['image_filename']
    if checksum(pdf)!=m['source_sha256'] or checksum(image)!=m['image_sha256']:raise ValueError('PDF veya görüntü SHA-256 uyuşmuyor; analiz durduruldu.')
    return m,image

def identity():
    return {'model':MODEL,'revision':REVISION,'prompt':PROMPT,'max_new_tokens':256,'device':'cpu','schema_version':1}

def load(path=OUTPUT):
    path=Path(path)
    if not path.exists():return {'identity':identity(),'results':{}}
    x=json.loads(path.read_text())
    if x.get('identity')!=identity() or not isinstance(x.get('results'),dict):raise ValueError('Görsel checkpoint yapılandırması uyuşmuyor.')
    return x

def save(data,path=OUTPUT):
    if data.get('identity')!=identity():raise ValueError('Görsel checkpoint yapılandırması uyuşmuyor.')
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);fd,tmp=tempfile.mkstemp(dir=path.parent,prefix='.vlm_')
    try:
        with os.fdopen(fd,'w') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
        d=os.open(path.parent,os.O_RDONLY)
        try:os.fsync(d)
        finally:os.close(d)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

def cached(page,path=OUTPUT):
    m,_=page_metadata(page);record=load(path)['results'].get(str(page))
    if record and (record.get('image_sha256')!=m['image_sha256'] or record.get('pdf_sha256')!=m['source_sha256']):raise ValueError('Checkpoint kaynak özeti uyuşmuyor.')
    return record
