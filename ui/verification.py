"""Kullanıcının kontrolünde elle dış değerlendirme; ağa veri göndermez."""
from dataclasses import asdict
import hashlib
import streamlit as st
from src.verification.manual_verifier import ManualVerifier,package_text
from src.verification.schemas import VerificationStatus

def render_manual_panel(question,item,index):
    sources=item.get('selected_chunks',[])
    record_key=hashlib.sha256((question+'\0'+item.get('answer','')).encode()).hexdigest()
    with st.expander('Manuel anlamsal değerlendirme · isteğe bağlı'):
        st.warning('Henüz otomatik anlamsal doğrulama yapılmadı. Dış model değerlendirmesi bağımsız insan doğrulaması değildir.')
        payload=package_text(question,item.get('answer',''),sources)
        st.text_area('Manuel değerlendirme paketi',value=payload,height=220,key=f'verify_package_{index}')
        st.download_button('Paketi indir',payload,file_name=f'aero_verification_{index}.json',mime='application/json',key=f'verify_download_{index}')
        if not sources:
            st.info('Eşleştirilecek bağlam kaynağı yok.');return
        with st.form(f'manual_verification_{index}'):
            claim=st.text_area('Değerlendirilen iddia',key=f'verify_claim_{index}')
            source=st.selectbox('İddiaya bağlı kaynak', [c['source_id'] for c in sources],key=f'verify_source_{index}')
            status=st.selectbox('Manuel dış model kararı',['SUPPORTED','CONTRADICTED','INSUFFICIENT_EVIDENCE'],key=f'verify_decision_{index}')
            verifier=st.text_input('Dış değerlendirici / model adı',key=f'verify_who_{index}')
            reason=st.text_area('Manuel girilen gerekçe',key=f'verify_reason_{index}')
            submitted=st.form_submit_button('Manuel değerlendirmeyi kaydet')
        if submitted:
            try:
                record=ManualVerifier(sources,verifier).verify(claim,source,VerificationStatus(status),reason)
                st.session_state.setdefault('manual_verifications',[]).append({'record_key':record_key,**asdict(record)})
                st.success('Manuel dış model değerlendirmesi bu oturuma kaydedildi.')
            except ValueError as e:st.error(str(e))
        for row in st.session_state.get('manual_verifications',[]):
            if row.get('record_key')==record_key and row['source_id'] in [c['source_id'] for c in sources] and row['source_text'] in [c['text'] for c in sources]:
                st.json(row)

def render_nli_panel(question,item,index):
    from src.verification.nli_verifier import MODEL,validate_claim
    sources=item.get('selected_chunks',[])
    with st.expander('Yerel NLI ile iddia denetimi · isteğe bağlı'):
        st.caption(f'Model: {MODEL} · sonuçlar yalnız model tahminidir; skor kalibre edilmiş doğruluk olasılığı değildir. Atıfsız cevap atıflı hâle gelmez.')
        st.caption('Entailment: model destek tespit etti · Contradiction: model olası çelişki tespit etti · Neutral: model desteği yetersiz buldu. Kaynakta bilgi bulunmaması iddianın yanlış olduğu anlamına gelmez.')
        if not sources: st.info('Kaynak parçası bulunmadı; doğrulama yapılamaz.');return
        validation=item.get('validation') or {};parsed=validation.get('data') or {}
        claims=[c.get('text','') for c in parsed.get('claims',[]) if isinstance(c,dict) and c.get('text')] if isinstance(parsed,dict) else []
        with st.form(f'nli_form_{index}'):
            claim=st.text_area('Atomik iddia',value=claims[0] if claims else '',key=f'nli_claim_{index}')
            source=st.multiselect('Karşılaştırılacak bağlam kaynakları',[c['source_id'] for c in sources],default=[sources[0]['source_id']],key=f'nli_source_{index}')
            submitted=st.form_submit_button('Yerel NLI ile denetle')
        if submitted:
            st.session_state.pop(f'nli_result_{index}',None)
            try:
                from src.sequential import run_worker
                from .assistant import query_lock
                from src.verification.policies import find_source
                validate_claim(claim,question)
                if not source: raise ValueError('En az bir kaynak seçin.')
                chosen=[find_source(s,sources) for s in source]
                with query_lock():
                    result,metrics=run_worker({'stage':'nli','items':[{'id':c['source_id'],'premise':c['text'],'hypothesis':claim,'question':question} for c in chosen]})
                if metrics.get('memory_alert'): raise RuntimeError('Bellek koruması uyarısı; sonuç kullanılmadı.')
                st.session_state[f'nli_result_{index}']={'claim':claim,'sources':chosen,'results':result['items'],'model':result['model'],'scope_key':hashlib.sha256((question+'\0'+item.get('answer','')).encode()).hexdigest()}
            except Exception as exc: st.error('NLI tamamlanamadı; doğrulanmış kabul edilmedi: '+str(exc))
        row=st.session_state.get(f'nli_result_{index}')
        scope=hashlib.sha256((question+'\0'+item.get('answer','')).encode()).hexdigest()
        if row and row['scope_key']==scope:
            from src.verification.policies import summarize_sources
            st.write('İddia:',row['claim'])
            cited={c.get('source_id') for c in item.get('citations',[])}
            for c,r in zip(row['sources'],row['results']):
                st.write('Kaynak metni:',c['text'])
                st.caption(f"Kaynak {c['source_id']} · Fiziksel PDF: {c['pdf_page']} · Basılı: {c.get('printed_page') or 'belirlenmedi'} · {'Model atfı' if c['source_id'] in cited else 'Yalnız bağlam kaynağı'}")
                st.write(f"NLI: {r['nli_label']} · skor: {r['score']:.4f} · karar: {r['decision']} · süre: {r['elapsed_seconds']:.2f} sn")
            st.info(summarize_sources(row['results'])['reason'])
            st.warning('Çelişkili, belirsiz veya yüksek riskli sonuçları insan incelemesine yönlendirin. NLI tahmini bağımsız insan doğrulaması veya doğruluk garantisi değildir; cevap değiştirilmez.')
