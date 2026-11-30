"""Llama Guard 3 çıktı ayrıştırma ve yerel istek doğrulama."""
import re,time
import httpx

MODEL='llama-guard3:1b'
CATEGORIES={f'S{i}' for i in range(1,14)}
class GuardError(RuntimeError): pass

def parse_guard_output(raw,done_reason='stop'):
    if done_reason!='stop' or not isinstance(raw,str): raise GuardError('Sınıflandırma eksik veya geçersiz.')
    lines=[s.strip() for s in raw.strip().splitlines() if s.strip()]
    if lines==['safe']: return {'label':'safe','categories':[],'decision':'ALLOW'}
    if len(lines)==2 and lines[0]=='unsafe':
        categories=[s.strip() for s in lines[1].split(',')]
        if categories and all(c in CATEGORIES for c in categories) and len(set(categories))==len(categories):
            return {'label':'unsafe','categories':categories,'decision':'BLOCK'}
    raise GuardError('Tanınmayan güvenlik sınıflandırması; üretim durduruldu.')

def guard_messages(question,answer=None):
    if not isinstance(question,str) or not question.strip(): raise GuardError('Soru boş olamaz.')
    if answer is not None and (not isinstance(answer,str) or not answer.strip()): raise GuardError('Cevap boş olamaz.')
    # Unverified token lengths fail closed; small bounded requests rely on server-enforced no truncation.
    if len(question.encode('utf-8'))+len((answer or '').encode('utf-8'))>2048: raise GuardError('Girdi uzunluğu güvenilir biçimde denetlenemiyor; kesilmedi.')
    return [{'role':'user','content':question}]+([{'role':'assistant','content':answer}] if answer is not None else [])

def classify(question,answer=None,client=None):
    messages=guard_messages(question,answer);start=time.perf_counter()
    payload={'model':MODEL,'messages':messages,'stream':False,'keep_alive':0,'truncate':False,'shift':False,'options':{'num_ctx':8192,'num_predict':64,'temperature':0}}
    def send(c):
        version=c.get('/api/version');version.raise_for_status()
        if version.json().get('version')!='0.40.18': raise GuardError('Sunucunun kesme koruması bu sürüm için doğrulanmadı.')
        return c.post('/api/chat',json=payload)
    try:
        if client is None:
            with httpx.Client(base_url='http://127.0.0.1:11434',timeout=180,trust_env=False) as c: response=send(c)
        else: response=send(client)
        response.raise_for_status(); data=response.json()
    except (httpx.HTTPError,ValueError) as exc: raise GuardError('Ollama Llama Guard isteği başarısız veya yanıtı geçersiz.') from exc
    count=data.get('prompt_eval_count')
    if data.get('done') is not True or not isinstance(count,int) or count > 8192-64:
        raise GuardError('Bağlam sınırı veya tam yanıt doğrulanamadı; sınıflandırma kullanılmadı.')
    parsed=parse_guard_output(data.get('message',{}).get('content'),data.get('done_reason'))
    return {**parsed,'raw_classification':data['message']['content'],'elapsed_seconds':time.perf_counter()-start,'target':'assistant' if answer is not None else 'user','load_duration_ns':data.get('load_duration'),'prompt_eval_count':data.get('prompt_eval_count')}
