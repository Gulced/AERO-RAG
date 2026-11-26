"""NLI checkpoint: doğrulanmış kimlik ve her tahminde atomik, kalıcı kayıt."""
import hashlib,json,os,tempfile
from pathlib import Path
from .nli_verifier import MODEL,REVISION

CONFIG={'model':MODEL,'revision':REVISION,'device':'cpu','batch_size':1,'max_tokens':512,'ambiguity_max_min':0.5,'ambiguity_margin_min':0.1,'schema_version':1}

def digest(data):return hashlib.sha256(data).hexdigest()
def identity(dataset_path,kind,group_size=3):return {'dataset_sha256':digest(Path(dataset_path).read_bytes()),'kind':kind,'config':{**CONFIG,'group_size':group_size}}

def load_or_create(path,ident):
    path=Path(path)
    if path.exists():
        data=json.loads(path.read_text())
        if data.get('identity')!=ident or not isinstance(data.get('results'),dict):raise ValueError('Checkpoint model, veri özeti veya ayarları uyuşmuyor.')
        return data
    return {'identity':ident,'results':{},'groups':[],'status':'pending'}

def save(path,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(prefix='.nli_checkpoint_',dir=path.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf8') as f:
            json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
        d=os.open(path.parent,os.O_RDONLY)
        try:os.fsync(d)
        finally:os.close(d)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
