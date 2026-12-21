"""Tekrar kullanılan sunum bileşenleri ve salt okunur dosya yardımcıları."""
import json,sqlite3
from pathlib import Path
import streamlit as st
from src.config import ROOT,DATA,DB_DIR_V2,COLLECTION_V2

WARNING='AERO-RAG akademik araştırma prototipidir. Gerçek uçuş operasyonları veya emniyet kararlarında kullanılmamalıdır.'

def read_json(path,default=None):
    try: return json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError,ValueError): return default

def manifest(): return read_json(DB_DIR_V2/'index_manifest.json',{})
def sources(): return read_json(DATA/'sources.json',[])
def result_file(name): return read_json(ROOT/'results'/name,None)
def database_count():
    p=DB_DIR_V2/'chroma.sqlite3'
    if not p.exists(): return None
    try:
        with sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True) as c:
            row=c.execute('SELECT COUNT(*) FROM embeddings e JOIN segments s ON e.segment_id=s.id JOIN collections c ON s.collection=c.id WHERE c.name=?',(COLLECTION_V2,)).fetchone()
            return row[0]
    except sqlite3.Error: return None

def inject_style():
    st.markdown('''<style>
    .stApp {background: radial-gradient(ellipse at 85% -5%, #173653 0, #091524 43%);}
    [data-testid="stSidebar"] {background:#0b192a;border-right:1px solid #1e354b;}
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {color:#a8bfd1;}
    .block-container {padding-top:2.4rem; padding-bottom:3rem; max-width:1250px;}
    h1,h2,h3 {letter-spacing:-0.035em; color:#edf7ff !important;}
    h1 {font-size:2.55rem !important;}
    .eyebrow {color:#64d8e8;font-size:.72rem;letter-spacing:.16em;font-weight:700;text-transform:uppercase;}
    .hero-copy {color:#afc4d8; font-size:1.02rem;max-width:780px;line-height:1.65;}
    .hero {padding:2rem 2.2rem;border:1px solid #24445e;border-radius:18px;background:linear-gradient(120deg,#132a43,#0d1d30);margin-bottom:1.4rem;}
    .hero-title {font-size:2.7rem;line-height:1.08;font-weight:750;letter-spacing:-.045em;color:#f3fbff;margin:.5rem 0;}
    .hero-sub {font-size:1rem;color:#78d8e5;font-weight:550;}
    .panel {padding:1.15rem 1.3rem;background:#12243a;border:1px solid #213b53;border-radius:13px;min-height:116px;}
    .panel-title {color:#e8f4fb;font-weight:650;margin-bottom:.4rem;}
    .panel-copy {color:#adc4d5;font-size:.87rem;line-height:1.5;}
    [data-testid="stMetric"] {background:#12243a;border:1px solid #223e57;padding:1rem 1.15rem;border-radius:13px;}
    [data-testid="stMetricLabel"] {color:#b7cde0 !important;}
    [data-testid="stMetricValue"] {color:#e9f8ff !important;}
    .stButton>button[kind="primary"], .stFormSubmitButton button[kind="primary"] {background:#2babc8;border:0;color:#041a2a;font-weight:700;}
    .stButton>button,.stFormSubmitButton button {border-radius:9px;}
    div[data-testid="stAlert"] {border-radius:10px;}
    @media(max-width:700px){.block-container{padding-top:1.2rem}.hero{padding:1.4rem}.hero-title{font-size:2.1rem}}
    </style>''',unsafe_allow_html=True)

def section_label(text): st.markdown(f'<div class="eyebrow">{text}</div>',unsafe_allow_html=True)
def safety(): st.caption('⚠️ '+WARNING)
def human_time(ms): return '—' if ms is None else f'{ms/1000:.2f} sn'
