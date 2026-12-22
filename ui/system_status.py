import importlib.metadata,platform
import streamlit as st
from .components import section_label,database_count,manifest,safety
from src.config import ASSISTANT_MODEL,LLM_MODEL,MODEL,RERANKER_MODEL,OLLAMA_HOST

def inspect_status():
    info={'python':platform.python_version(),'streamlit':importlib.metadata.version('streamlit'),'ollama':'Erişilemiyor','models':{},'count':database_count(),'cached':{}}
    try:
        from huggingface_hub import try_to_load_from_cache
        for model in (MODEL,RERANKER_MODEL): info['cached'][model]=isinstance(try_to_load_from_cache(model,'config.json'),str)
    except Exception: pass
    try:
        import httpx,ollama
        # Python istemcisinde version() yok; sürüm doğrudan REST ucundan okunur.
        version=httpx.get(OLLAMA_HOST+'/api/version',timeout=2,trust_env=False).json()['version']
        listing=ollama.Client(host=OLLAMA_HOST,timeout=2).list()
        info['ollama']=version; info['models']={m.model for m in listing.models}
    except Exception as exc: info['ollama_error']=str(exc)
    return info

def render():
    section_label('ALTYAPI / DURUM');st.title('Sistem ve Mimari');st.caption('Yerel bileşenlerin durumu ve gelecek çalışma alanları.')
    info=inspect_status(); installed=info['models']
    st.subheader('Aktif altyapı')
    cached=info['cached']
    rows=[('Python',info['python']),('Ollama',info['ollama']),('Llama 3.1 8B · asistan','Kurulu' if ASSISTANT_MODEL in installed else 'Kurulu değil: ollama pull '+ASSISTANT_MODEL),('Llama 3.2 3B · hafif seçenek','Kurulu' if LLM_MODEL in installed else 'Doğrulanamadı'),('Multilingual E5',MODEL+(' · config önbellekte' if cached.get(MODEL) else ' · önbellek doğrulanamadı')),('ChromaDB',f"{info['count']} kayıt" if info['count'] is not None else 'Okunamadı'),('MiniLM reranker',RERANKER_MODEL+(' · config önbellekte' if cached.get(RERANKER_MODEL) else ' · önbellek doğrulanamadı')),('Canlı asistan','Arama modelleri ve LLM bellekte kalır'),('Sequential Model Execution','Mevcut · yalnız geçmiş deneylerde kullanıldı'),('Citation Validator','Mevcut · kimlik doğrulaması'),('Llama Guard 3 1B','Kurulu' if 'llama-guard3:1b' in installed else 'Kurulum doğrulanamadı')]
    for a,b in rows:
        c1,c2=st.columns([1,2]);c1.markdown('**'+a+'**');c2.write(b)
    st.caption('Önbellek kontrolü yalnızca model config dosyasını arar; tüm ağırlıkların veya çalışma durumunun kanıtı değildir. Kimlik doğrulaması anlamsal doğruluk garantisi değildir.')
    from src.security.firewall_adapter import PYTHON as FIREWALL_PYTHON
    st.info('LlamaFirewall: '+('ayrı ortam mevcut; 1.0.3 kurulum ve yerel tarama kaydı var' if FIREWALL_PYTHON.exists() else 'güvenlik ortamı bulunamadı')+'; korumalı modda yapılandırılmıştır.')
    st.info('Prompt Guard 2: İsteğe bağlı entegrasyon; dört örnekli gerçek CPU testi ve provisional geliştirme deneyi kaydedildi.')
    st.divider();st.subheader('Planlanan bileşenler')
    for name in ['Muse Verification','Muse Multimodal Analysis']: st.markdown(f'◌ **{name}** · Planlandı, aktif değil')
    safety()
