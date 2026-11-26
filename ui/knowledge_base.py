import streamlit as st
from src.config import PDF_DIR
from .components import sources,manifest,section_label,safety

def render():
    section_label('BELGELER / KAYNAKLAR');st.title('Bilgi Tabanı');st.caption('Resmî FAA belgeleri ve araştırma indeksinin kapsamı.')
    counts=manifest().get('statistics',{}).get('chunks_by_document',{})
    for src in sources():
        with st.container(border=True):
            st.subheader(src.get('title','Belge'))
            a,b,c=st.columns(3);a.metric('Fiziksel sayfa',src.get('page_count','—'));b.metric('İndeks parçaları',counts.get(src.get('document_id'),'—'));c.metric('Yayın yılı',src.get('publication_year','—'))
            st.write(f"**Kurum:** {src.get('organization','—')}  ·  **Belge no:** {src.get('document_number','—')}")
            st.link_button('Resmî kaynağı aç',src['source_url'])
            st.caption('SHA-256: '+src.get('sha256','—'))
            path=PDF_DIR/src.get('filename','')
            if path.is_file(): st.download_button('PDF dosyasını indir',path.read_bytes(),file_name=path.name,mime='application/pdf',key='pdf_'+src['document_id'])
            else: st.warning('Yerel PDF bulunamadı.')
    st.divider()
    from .multimodal import render as render_visuals
    render_visuals()
    st.divider();st.subheader('Gelecekteki belge alanı')
    st.file_uploader('PDF seçimi · deneysel alan',type=['pdf'],help='Seçilen dosya indekse eklenmez ve kalıcı olarak kaydedilmez.')
    st.info('PDF seçimi yalnızca ön hazırlıktır. Yeni belgeler mevcut araştırma indeksine eklenmez; ayrı kullanıcı koleksiyonu gelecekte geliştirilebilir.')
    safety()
