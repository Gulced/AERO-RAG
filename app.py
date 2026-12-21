"""AERO-RAG yerel araştırma arayüzü."""
import streamlit as st
from ui.components import inject_style,section_label,safety,manifest,sources,database_count,read_json
from src.config import ROOT

st.set_page_config(page_title='AERO-RAG',page_icon='✦',layout='wide',initial_sidebar_state='auto')
inject_style()
with st.sidebar:
    st.markdown('<div class="eyebrow">ARAŞTIRMA PLATFORMU</div>',unsafe_allow_html=True)
    st.markdown('## ✦ AERO-RAG')
    st.caption('Aviation Safety Intelligence')
    st.divider()
    page=st.radio('GEZİNME',['Genel Bakış','Yapay Zekâ Asistanı','Bilgi Tabanı','Deney ve Karşılaştırma','Sistem ve Mimari'],label_visibility='collapsed')
    st.divider();st.caption('YEREL ARAŞTIRMA ORTAMI')
    st.markdown('●  **Yerel çalışma**')
    st.caption('Ücretli API yok; tüm modeller bu bilgisayarda.')
    st.caption('Akademik prototip · Operasyonel kullanım için değildir.')

def overview():
    stats=manifest().get('statistics',{});count=database_count();docs=sources()
    st.markdown('''<div class="hero"><div class="eyebrow">HAVACILIK EMNİYETİ / YEREL YAPAY ZEKÂ</div><div class="hero-title">Bilgiye güvenli bir<br>araştırma penceresi.</div><div class="hero-sub">Aviation Safety Intelligence &amp; Research Platform</div><p class="hero-copy">Resmî havacılık emniyeti belgelerini yerel yapay zekâ ile keşfedin; yanıtları kaynak parçaları ve araştırma bulgularıyla birlikte inceleyin.</p></div>''',unsafe_allow_html=True)
    section_label('ARAŞTIRMA KAPSAMI')
    cols=st.columns(4)
    for col,label,value in zip(cols,['Resmî belge','Fiziksel PDF sayfası','İndekslenen sayfa','Araştırma parçası'],[len(docs) if docs else '—',stats.get('total_pages','—'),stats.get('indexable_pages','—'),count if count is not None else '—']): col.metric(label,value)
    st.write('')
    left,right=st.columns([1.25,1])
    with left:
        section_label('ÇALIŞMA AKIŞI');st.subheader('Belgeden bağlama')
        st.markdown('''<div class="panel"><div class="panel-title">01 &nbsp; Kaynakları bul</div><div class="panel-copy">Soru İngilizceye çevrilir; çok dilli E5 iki dilde FAA parçalarını arar.</div></div>''',unsafe_allow_html=True)
        st.write('')
        st.markdown('''<div class="panel"><div class="panel-title">02 &nbsp; Bağlamı sırala</div><div class="panel-copy">MiniLM CrossEncoder adayları yeniden sıralar; her parça fiziksel sayfasını korur.</div></div>''',unsafe_allow_html=True)
        st.write('')
        st.markdown('''<div class="panel"><div class="panel-title">03 &nbsp; Yanıtı incele</div><div class="panel-copy">Yerel Llama yanıtı, model atıfları ve kullanılan bağlam birbirinden ayrı sunulur.</div></div>''',unsafe_allow_html=True)
    with right:
        section_label('MODEL ENVANTERİ');st.subheader('Yerel araştırma yığını')
        with st.container(border=True):
            st.markdown('**Llama 3.1 8B**  ·  Asistanın dil modeli (3B hafif seçenek)')
            st.markdown('**Multilingual E5 Small**  ·  Embedding')
            st.markdown('**mMARCO MiniLMv2**  ·  Reranker')
            st.markdown('**ChromaDB**  ·  Kaynak erişimi')
            st.caption('8B model yaklaşık 5,5 GB bellek kullanır; sunum sırasında diğer ağır uygulamaları kapatın.')
        st.write('')
        section_label('DOĞRULAMA DURUMU')
        report=read_json(ROOT/'results/ui_test_status.json',None)
        if report: st.info(f"Son arayüz test kaydı: {report.get('summary','Kayıtlı')}")
        else: st.info('Son kod testleri için proje dokümantasyonuna bakın; arayüz test raporu henüz kaydedilmedi.')
        st.caption('Atıf kimliği kontrolü, bir yanıtın kaynakla anlamsal uyumunu doğrulamaz.')
    st.divider();safety()

if page=='Genel Bakış': overview()
elif page=='Yapay Zekâ Asistanı':
    from ui.assistant import render
    render()
elif page=='Bilgi Tabanı':
    from ui.knowledge_base import render
    render()
elif page=='Deney ve Karşılaştırma':
    from ui.experiments import render
    render()
elif page=='Sistem ve Mimari':
    from ui.system_status import render
    render()
