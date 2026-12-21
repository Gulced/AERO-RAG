"""Sorgu arayüzü: modeller yalnız sıralı backend worker'larında yüklenir."""
import contextlib,fcntl,hashlib,tempfile
from pathlib import Path
import streamlit as st
from src.config import ROOT,LLM_MODEL
from src.sequential import SequentialEngine
from .components import section_label,safety,human_time

MODES={'Baseline · doküman desteği yok':'baseline','Standart RAG':'rag','Reranked RAG':'reranked_rag','Karşılaştırma':'compare'}
EXAMPLES=['Örnek soru seçin','Tehlike ve risk arasındaki fark nedir?',"SMS'in dört temel bileşeni nelerdir?",'Havacılıkta Emniyet Yönetim Sistemi (SMS) nedir?','İnsan faktörlerinin havacılık emniyetine etkisi nedir?']
EVENTS={'retrieval_started':"Sorgu embedding’i hazırlanıyor ve kaynaklar aranıyor.",'retrieval_completed':'Kaynak araması tamamlandı.','reranking_started':'Kaynaklar yeniden sıralanıyor.','reranking_completed':'Yeniden sıralama tamamlandı.','generation_started':'LLM cevabı üretiliyor.','generation_completed':'Cevap üretimi tamamlandı.','citation_validation_started':'Kaynak kimlikleri kontrol ediliyor.'}

@contextlib.contextmanager
def query_lock():
    name='aero-rag-'+hashlib.sha256(str(ROOT).encode()).hexdigest()[:16]+'.lock'
    path=Path(tempfile.gettempdir())/name
    with path.open('a+') as file:
        try: fcntl.flock(file.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError as exc: raise RuntimeError('Başka bir ağır sorgu çalışıyor; tamamlanmasını bekleyin.') from exc
        try: yield
        finally: fcntl.flock(file.fileno(),fcntl.LOCK_UN)

def error_message(exc):
    message=str(exc); lower=message.lower()
    if any(x in lower for x in ('bellek','swap','memory','basınç','baskı')): return 'Bellek koruması işlemi durdurdu: '+message
    if any(x in lower for x in ('ollama','connect','bağlan')): return 'Ollama bağlantısı kurulamadı veya model kullanılamıyor: '+message
    return 'İşlem tamamlanamadı: '+message

def render_result(item):
    mode=item.get('mode','');labels={'baseline':'Baseline','rag':'Standart RAG','reranked_rag':'Reranked RAG'}
    st.markdown('### '+labels.get(mode,mode))
    st.caption('Cevap üretimi: '+('kaynak bulunamadı; model çağrılmadı' if item.get('citation_validation_status')=='no_retrieval_results' else 'model çıktısı alındı'))
    if mode=='baseline': st.caption('Doküman destekli olmayan model yanıtı')
    validation=item.get('validation') or {}
    if item.get('structured'):
        st.caption('JSON: '+('kontrol edilmedi' if validation.get('json_valid') is None else 'geçerli' if validation.get('json_valid') else 'geçersiz')+' · Şema: '+('kontrol edilmedi' if validation.get('schema_valid') is None else 'geçerli' if validation.get('schema_valid') else 'geçersiz')+' · Atıf durumu: '+str(validation.get('citation_validation_status','belirlenmedi')))
        parsed=validation.get('data')
        if validation.get('json_valid') is None:
            st.info('Kaynak bulunmadı; model çağrılmadı ve yapılandırılmış çıktı üretilmedi.')
        elif not validation.get('schema_valid'):
            st.warning('Yapılandırılmış yanıt doğrulanamadı; ham çıktı aşağıdadır. İsterseniz Structured Output seçimini kaldırıp soruyu kendiniz yeniden çalıştırın.')
            if validation.get('errors'): st.caption('Doğrulama ayrıntısı: '+str(validation['errors']))
            st.code(item.get('answer',''),language='json')
        elif isinstance(parsed,dict):
            if parsed.get('answer_status')=='insufficient_evidence': st.info('Model yeterli kaynak bulunamadığını bildirdi.')
            for claim in parsed.get('claims',[]):
                st.write(claim.get('text',''))
                if claim.get('source_ids'): st.caption('Modelin belirttiği kimlikler: '+', '.join(claim['source_ids']))
            for note in parsed.get('limitations',[]): st.caption('Sınırlılık: '+str(note))
        else: st.info(item.get('answer','Yanıt yok.'))
    else: st.write(item.get('answer','Yanıt yok.'))
    if item.get('memory_alert'): st.warning('Bellek koruması yüksek swap hareketi bildirdi; sonraki işlem durduruldu.')
    cols=st.columns(2);cols[0].metric('Üretim süresi',human_time(item.get('generation_latency_ms')));cols[1].metric('Toplam süre',human_time(item.get('total_latency_ms')))
    if mode=='baseline': return
    st.markdown('#### Modelin doğrulanabilir atıfları')
    cites=item.get('citations',[])
    if item.get('structured') and not validation.get('schema_valid'): cites=[]
    if cites:
        for c in cites:
            printed=c.get('printed_page') or 'belirlenmedi'
            st.write(f"[{c['source_id']}] {c['document_title']} · Fiziksel PDF: {c['pdf_page']} · Basılı: {printed}")
        st.caption('Kimlik eşleşmesi, iddianın kaynak tarafından anlamsal olarak desteklendiğini garanti etmez.')
    else: st.warning('Model doğrulanabilir bir kaynak kimliği üretmedi.')
    invalid=item.get('invalid_citations',[])
    if invalid: st.error('Geçersiz kaynak kimlikleri: '+', '.join(map(str,invalid)))
    st.caption('Anlamsal kaynak desteği ayrıca değerlendirilmediyse doğrulanmamıştır.')
    candidates=item.get('retrieval_candidates',[])
    if candidates:
        with st.expander('Retrieval adayları · yeniden sıralama öncesi'):
            for i,c in enumerate(candidates,1):
                st.write(f"{i}. {c.get('document_title','Belge')} · PDF {c.get('pdf_page','—')} · parça {c.get('chunk_id','—')}")
    st.markdown('#### Cevap üretiminde kullanılan bağlam parçaları')
    if mode=='reranked_rag': st.caption('Bunlar reranker tarafından seçilen kaynaklardır.')
    selected=item.get('selected_chunks',[])
    if not selected: st.info('Cevap üretimi için kaynak parçası bulunmadı.')
    for c in selected:
        with st.expander(f"{c.get('source_id','Kaynak')} · {c.get('document_title','Belge')} · PDF {c.get('pdf_page','—')}"):
            st.caption(f"Fiziksel PDF sayfası: {c.get('pdf_page','—')} | Basılı sayfa: {c.get('printed_page') or 'belirlenmedi'}")
            st.write(c.get('text',''))
            score=c.get('cosine_similarity',c.get('similarity'))
            if isinstance(score,(float,int)): st.caption(f'Kosinüs benzerliği: {score:.4f} · doğruluk yüzdesi değildir')
            if isinstance(c.get('reranker_score'),(float,int)): st.caption(f"Reranker skoru: {c['reranker_score']:.4f} · olasılık değildir")
            if c.get('original_rank') is not None and c.get('reranked_rank') is not None:
                st.caption(f"İlk sıralama: {c['original_rank']} → Yeniden sıralama: {c['reranked_rank']}")
            if c.get('source_url'): st.link_button('Belgenin resmî kaynağı',c['source_url'])

VIEWS=['Canlı Asistan','Karşılaştırmalı Deney']

def render():
    section_label('YEREL MODEL / KAYNAKLI ARAŞTIRMA');st.title('Yapay Zekâ Asistanı');st.caption('Sorunuzu yazın; yanıt ve kaynak parçalarını birlikte inceleyin.')
    view=st.segmented_control('Görünüm',VIEWS,default=VIEWS[0],key='assistant_view',label_visibility='collapsed')
    if view!=VIEWS[1]:
        from .chat import render_chat
        render_chat();safety();return
    render_lab()

def render_lab():
    st.info('Yanıtlar yerelde üretilir. Kaynak kimliği doğrulaması, cevap doğruluğunu veya kaynak uyumunu garanti etmez.')
    st.caption('Ekonomik Mod hafif yerel tarama yapar; tam AI güvenlik koruması sağlamaz.')
    st.caption('Düşük Bellek Modunda kesin bağlam kontrolü henüz doğrulanmadı; güvenlik için cevap üretimi kapalıdır.')
    with st.form('question_form'):
        profile=st.selectbox('Çalışma profili',['Ekonomik Mod','Tam Korumalı Mod','Deneysel Mod'])
        mode_label=st.selectbox('Deneysel çalışma yöntemi',list(MODES),index=1,help='Yalnız Deneysel Modda kullanılır.')
        example=st.selectbox('Örnek sorular (metin alanı boşsa kullanılır)',EXAMPLES)
        question=st.text_area('Sorunuz',value='',placeholder='Örn. Havacılıkta tehlike ve risk arasındaki fark nedir?',height=110)
        a,b=st.columns(2)
        with a: st.selectbox('Dil modeli',[LLM_MODEL],help='Varsayılan yerel model.')
        with b: structured=st.checkbox('Structured Output',help='Mevcut Llama ile JSON şeması kullanır; JSON, şema ve atıflar ayrı doğrulanır.')
        st.checkbox('Llama 3.1 8B · bellek riski nedeniyle devre dışı',disabled=True,help='Önceki kısa denemede yüksek swap-out görüldü.')
        security_enabled=profile=='Tam Korumalı Mod'
        content_guard_enabled=security_enabled
        low_memory=st.checkbox('Düşük Bellek Modu',help='3B, 2048 context, 256 çıktı tokeni; embedding ve reranker CPU, batch 1. Henüz gerçek modelle doğrulanmadı.')
        submitted=st.form_submit_button('Soruyu çalıştır',type='primary',width='stretch')
    if submitted:
        st.session_state.pop('security_status',None)
        question=question.strip() or (example if example != EXAMPLES[0] else '')
        if not question: st.error('Lütfen bir soru girin.')
        else:
            selected_mode=MODES[mode_label] if profile=='Deneysel Mod' else 'reranked_rag'
            modes=['baseline','rag','reranked_rag'] if selected_mode=='compare' else [selected_mode]
            completed_this_run=0
            try:
                with query_lock():
                    kwargs={'model':LLM_MODEL}
                    if profile!='Deneysel Mod': kwargs['local_security']=True
                    if low_memory: kwargs['low_memory']=True
                    if security_enabled: kwargs['security_enabled']=True
                    if content_guard_enabled: kwargs['content_guard_enabled']=True
                    engine=SequentialEngine(**kwargs)
                    for mode in modes:
                        with st.status(f'{mode}: işlem hazırlanıyor',expanded=True) as status:
                            def progress(event):
                                label=EVENTS.get(event,event);status.update(label=label,state='running')
                            try:
                                result=engine.answer(question,mode,structured=structured,progress=progress)
                            except Exception:
                                status.update(label=f'{mode}: işlem durduruldu',state='error',expanded=True)
                                raise
                            if completed_this_run==0:
                                st.session_state['last_question']=question;st.session_state['last_results']=[];st.session_state.pop('failed_question',None)
                            st.session_state['security_status']={'decision':'ALLOW','items':result.get('security_results',[])} if profile!='Deneysel Mod' else {'decision':'DISABLED'}
                            # Keep display data only; do not retain models, all candidates or telemetry samples.
                            display_result={k:v for k,v in result.items() if k not in ('retrieved_chunks','ollama_loaded_samples','metrics')}
                            display_result['retrieval_candidates']=[{k:c.get(k) for k in ('document_title','pdf_page','chunk_id')} for c in result.get('retrieved_chunks',[])]
                            st.session_state['last_results'].append(display_result)
                            completed_this_run+=1
                            status.update(label=f'{mode}: tamamlandı',state='complete',expanded=False)
                        if result.get('memory_alert'):
                            st.warning('Bellek koruması nedeniyle kalan karşılaştırma adımları durduruldu.');break
            except Exception as exc:
                st.session_state['failed_question']=question
                from src.security.schemas import SecurityStop
                if isinstance(exc,SecurityStop):
                    st.session_state['security_status']=exc.result
                    st.error('Güvenlik kontrolü üretimi durdurdu: '+str(exc))
                else: st.error(error_message(exc))
    st.markdown('#### Yapay zekâ güvenliği')
    from src.security.firewall_adapter import PYTHON as FIREWALL_PYTHON
    st.caption('LlamaFirewall: '+('ayrı ortam mevcut · kurulum ve gerçek yerel test kaydı: 1.0.3' if FIREWALL_PYTHON.exists() else 'güvenlik ortamı bulunamadı')+' · korumalı modda soru ve kaynak taraması')
    st.caption('Prompt Guard 2: isteğe bağlı · dört örnekli gerçek CPU testi ve provisional geliştirme deneyi kaydedildi')
    st.caption('RegexScanner: '+('Etkin' if profile!='Deneysel Mod' else 'DISABLED'))
    st.caption('HiddenASCIIScanner: '+('Etkin' if profile!='Deneysel Mod' else 'DISABLED'))
    st.caption('Prompt Guard 2: '+('Etkin' if security_enabled else 'DISABLED'))
    st.caption('Llama Guard 3 1B girdi ve çıktı: '+('Etkin' if content_guard_enabled else 'DISABLED')+' · safe sonucu doğruluk garantisi değildir')
    st.caption('Citation Validator: kaynak kimliği kontrolü; anlamsal doğruluk değildir.')
    st.caption('Prompt Guard etkin: '+('Evet' if security_enabled else 'Hayır · korumasız araştırma modu'))
    from huggingface_hub import try_to_load_from_cache
    from src.security.prompt_guard import MODEL as GUARD_MODEL, REVISION as GUARD_REVISION
    cached=try_to_load_from_cache(GUARD_MODEL,'model.safetensors',revision=GUARD_REVISION)
    st.caption('Model ağırlıkları: '+('Önbellekte görünüyor; çalışma doğrulanmadı' if isinstance(cached,str) else 'Yerelde doğrulanamadı'))
    if profile!='Deneysel Mod' and st.session_state.get('security_status'):
        st.json(st.session_state['security_status'])
    elif security_enabled or content_guard_enabled: st.info('Kullanıcı sorusu ve kaynaklar henüz taranmadı.')
    elif profile=='Ekonomik Mod': st.info('Yerel tarayıcılar kullanılır; Prompt Guard ve Llama Guard kullanılmaz. Henüz sorgu tamamlanmadı.')
    else: st.info('DISABLED · Bu modda soru ve kaynaklar taranmaz.')
    if st.session_state.get('last_results'):
        st.divider()
        if st.session_state.get('failed_question'):
            st.warning('Son deneme tamamlanmadı. Aşağıdaki cevap önceki tamamlanan sorguya aittir: '+st.session_state.get('last_question',''))
        st.caption('SON TAMAMLANAN SORU');st.subheader(st.session_state.get('last_question',''))
        from .verification import render_manual_panel,render_nli_panel
        for index,result in enumerate(st.session_state['last_results']):
            with st.container(border=True):
                render_result(result)
                render_nli_panel(st.session_state.get('last_question',''),result,index)
                render_manual_panel(st.session_state.get('last_question',''),result,index)
    safety()
