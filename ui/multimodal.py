"""Görsel inceleme alanı: test edilmemiş model sonuçlarını uydurmaz."""
import streamlit as st
import pymupdf
from src.config import ROOT
from src.multimodal.checkpoint import MODEL,page_metadata,cached

def render():
    st.subheader('PDF görsel analizi · deneysel')
    st.warning('Görsel açıklamalar hatalı veya uydurma bilgi içerebilir; insan doğrulaması gerekir. Bu özellik Multimodal RAG değildir.')
    page=st.selectbox('Fiziksel PDF sayfası',[116,117],format_func=lambda x:f'{x} · basılı E-{x-114}',key='vlm_page')
    try:
        meta,image=page_metadata(page);st.image(str(image),caption=f"AC 120-92D · PDF {page} · basılı {meta['printed_page']}")
        with pymupdf.open(ROOT/'data/pdfs'/meta['source_filename']) as pdf: text=pdf[page-1].get_text()
        with st.expander('Klasik PDF metni'):st.text(text);st.caption(f'{len(text)} karakter · sayfadaki görseller OCR ile çözülmedi.')
        st.caption(f'Model: {MODEL} · CPU · gerçek model testi tamamlanamadı: torchvision paketi kurulu değil')
        if st.button('Yerel görsel analizi başlat',key='vlm_run'):
            try:
                from src.sequential import run_worker
                from ui.assistant import query_lock
                with query_lock():result,measurement=run_worker({'stage':'vlm','page':page},timeout=600)
                if measurement.get('memory_alert'):st.warning('Bellek koruması uyarısı: sonraki işlemler durdurulmalı.')
                st.success('İşlem tamamlandı; model çıktısı henüz insan tarafından doğrulanmadı.')
            except Exception as e:st.error('Görsel analiz tamamlanmadı: '+str(e))
        record=cached(page)
        if record:
            st.markdown('**Model açıklaması · doğrulanmamış**');st.write(record['description']);st.caption(f"Süre: {record['elapsed_seconds']:.2f} sn · İnsan incelemesi: {record['human_review']}")
        else:st.info('Bu sayfa için gerçek model analizi kaydı yok.')
    except Exception as e:st.error('PDF/görsel doğrulama başarısız: '+str(e))
