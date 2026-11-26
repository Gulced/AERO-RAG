"""Ayrı ortamda yerel tarama; güvenlik girdisi veya stderr kaydedilmez."""
import json,os,subprocess
from pathlib import Path
from src.config import ROOT

PYTHON=ROOT/'.venv-security/bin/python'

def scan_local(text,role,timeout=20):
    if role not in ('question','source','model_result'): return {'decision':'ERROR','reason':'Desteklenmeyen rol'}
    if not PYTHON.exists(): return {'decision':'UNAVAILABLE','reason':'Güvenlik ortamı yok'}
    env=os.environ.copy();env['HF_HUB_OFFLINE']='1';env['TRANSFORMERS_OFFLINE']='1'
    try:
        request={'role':role,'model_result':text} if role=='model_result' else {'role':role,'text':text}
        proc=subprocess.run([str(PYTHON),'-m','src.security.firewall_worker'],input=json.dumps(request,ensure_ascii=False),capture_output=True,text=True,cwd=ROOT,env=env,timeout=timeout)
        if proc.returncode: return {'decision':'ERROR','reason':'Güvenlik worker başarısız'}
        result=json.loads(proc.stdout)
        if result.get('decision') not in ('ALLOW','BLOCK','REVIEW','ERROR','UNAVAILABLE'): raise ValueError()
        return {k:result[k] for k in ('decision','reason','scanner','framework','role','components') if k in result}
    except subprocess.TimeoutExpired: return {'decision':'ERROR','reason':'Güvenlik worker zaman aşımı'}
    except (OSError,ValueError,TypeError): return {'decision':'ERROR','reason':'Güvenlik worker sonucu okunamadı'}
