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
