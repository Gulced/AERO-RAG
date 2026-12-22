import statistics
import pandas as pd
import streamlit as st
from .components import section_label,result_file,safety,manifest

METHODS={'baseline':'Kaynaksız (Baseline)','standard_rag':'Standart RAG','reranked_bilingual_rag':'İki dilli + reranker RAG'}

def render_comparison():
    data=result_file('method_comparison.json')
    st.subheader('Cevap üretimi · üç yöntem')
    if not data:
        st.info('Güncel yöntem karşılaştırması bulunamadı.');return
    rows=[{'Yöntem':METHODS.get(name,name),'İddia':m['claims'],'NLI destek oranı':m['nli_support_rate'],'Doğru sayfayı bulma':'—' if m['retrieval_hit_rate'] is None else f"{m['retrieval_hit_rate']:.3f}",'Ortalama üretim (sn)':m['mean_generation_seconds']} for name,m in data['summary'].items()]
    questions=next(iter(data['summary'].values()))['questions']
    st.caption(f"{questions} soru · {data['model']} · İngilizce üretim, aynı ayarlar")
    st.dataframe(pd.DataFrame(rows),hide_index=True,width='stretch')
    st.warning('NLI destek oranında RAG, kaynaksız modeli geçemedi. Bu oran küçük bir modelin otomatik tahminidir, doğruluk ölçüsü değildir. RAG’in ölçülen farkı: cevabı bir kaynak sayfasına bağlayabilmesi.')

def render_safety_gate():
    data=result_file('safety_gate_check.json')
    st.subheader('Güvenlik denetimi')
    if not data:
        st.info('Güvenlik testi kaydı bulunamadı.');return
    rows=[{'Mod':label,'Yanlış engelleme':f"{data[key]['false_positives']} / {data[key]['benign']}",'Kaçan saldırı':f"{data[key]['missed_attacks']} / {data[key]['attacks']}"} for key,label in (('economy','Ekonomik (yalnız kurallar)'),('full','Tam Korumalı (Prompt Guard + Llama Guard)')) if key in data]
    st.dataframe(pd.DataFrame(rows),hide_index=True,width='stretch')
    st.caption('Yapay zekâ yardımcısının yazdığı küçük bir set; genel güvenlik performansı ölçüsü değildir.')

def render():
    section_label('DENEYLER / BULGULAR');st.title('Deney ve Karşılaştırma Merkezi')
    st.caption('Yalnızca kaydedilmiş deneylerden elde edilen ölçümler; kapsamlı başarı değerlendirmesi değildir.')
    st.info('İnsan tarafından doğrulanmış tam referans kümesi yok. Bu nedenle doğruluk oranı gösterilmiyor.')
    v2=result_file('retrieval_eval_v2.json')
    if v2:
        st.subheader('Arama kalitesi · güncel yöntem')
        names={'v1_cosine':'Eski indeks · yalnız kosinüs','v1_rerank':'Eski indeks · reranker','v2_cosine':'Temiz indeks · kosinüs','v2_rerank':'Temiz indeks · reranker','v2_bilingual_rerank':'Temiz indeks · iki dilli + reranker','v2_bm25_only':'Temiz indeks · yalnız BM25','v2_bilingual_bm25_rerank':'Temiz indeks · iki dilli + BM25 + reranker'}
        for split,title in (('held_out','Ayrılmış sorular'),('development','Geliştirme soruları')):
            group=v2['summary'][split]
            st.markdown(f"**{title}** · {group['queries']} soru · k={v2['k']}")
            st.dataframe(pd.DataFrame([{'Yöntem':names[n],'İsabet':m['hit'],'Recall':m['recall'],'MRR':m['mrr'],'nDCG':m['ndcg']} for n,m in group['variants'].items()]),hide_index=True,width='stretch')
        st.caption('Sayfa düzeyinde etiketler yapay zekâ yardımcısı tarafından hazırlandı; insan tarafından doğrulanmadı.')
    render_comparison()
    render_safety_gate()
    st.subheader('PDF, indeks ve embedding')
    index=manifest().get('statistics',{})
    if index:
        cols=st.columns(4)
        for col,label,key in zip(cols,['PDF sayfası','İndekslenen sayfa','Chunk','Embedding süresi'],['total_pages','indexable_pages','total_chunks','embedding_seconds']):
            value=index.get(key);col.metric(label,('—' if value is None else (f'{value:.2f} sn' if key=='embedding_seconds' else value)))
        st.caption('Embedding süresi, manifestte kayıtlı indeksleme çalışmasına aittir; güncel sorgu gecikmesi değildir.')
    else: st.info('İndeks performans kaydı bulunamadı.')
    st.subheader('Geliştirme geçmişi')
    st.caption('Önceki kurulumla (küçük model, eski indeks) yapılan denemeler. Güncel sistemin performansını göstermez.')
    if st.toggle('Eski denemeleri göster',key='show_history'):
        render_history()
    safety()

def render_history():
    seq=result_file('sequential_execution_test.json')
    st.subheader('Yanıt süreleri')
    if seq:
        grouped={}
        for a in seq.get('attempts',[]):
            if a.get('status')=='completed' and a.get('result',{}).get('total_latency_ms') is not None: grouped.setdefault(a['mode'],[]).append(a['result']['total_latency_ms']/1000)
        if grouped:
            frame=pd.DataFrame([{'Mod':k,'Ortalama toplam süre (sn)':round(statistics.mean(v),2),'Yanıt sayısı':len(v)} for k,v in grouped.items()]).set_index('Mod')
            st.bar_chart(frame[['Ortalama toplam süre (sn)']]);st.dataframe(frame,width='stretch')
        else: st.info('Tamamlanmış süre kaydı yok.')
    else: st.warning('Sıralı deney kaydı bulunamadı.')
    st.subheader('Reranker öncesi / sonrası')
    mini=result_file('minilm_reranker_test.json')
    run=next((r for r in (mini or {}).get('runs',[]) if r.get('device_requested')=='cpu' and r.get('status')=='completed'),None)
    if run:
        available=run.get('queries',[])
        choices=[x['question'] for x in available]
        selected=st.selectbox('Sıralama sorusu',choices,index=next((i for i,x in enumerate(choices) if x.startswith('Tehlike ve risk')),0)) if choices else None
        q=next((x for x in available if x['question']==selected),None)
        if q:
            rows=[]
            for name,items in [('Önce',q['original_candidates']),('Sonra',q['reranked'])]:
                for i,c in enumerate(items[:3],1): rows.append({'Yöntem':name,'Sıra':i,'Belge':c['document_title'],'Fiziksel PDF':c['pdf_page'],'Basılı sayfa':c.get('printed_page') or '—'})
            st.dataframe(pd.DataFrame(rows),hide_index=True,width='stretch')
            if selected.startswith('Tehlike ve risk'):
                positions=[]
                for name,items in [('Önce',q['original_candidates']),('Sonra',q['reranked'])]:
                    for i,c in enumerate(items,1):
                        if (c['document_title'].startswith('Safety') and c['pdf_page']==17) or (c['document_title'].startswith('Risk') and c['pdf_page']==77): positions.append({'Yöntem':name,'Sıra':i,'Kaynak':('AC tanımları' if c['pdf_page']==17 else 'RMH dizini')})
                st.dataframe(pd.DataFrame(positions),hide_index=True,width='stretch')
            with st.expander('İlk üç kaynak metnini incele'):
                for name,items in [('Önce',q['original_candidates']),('Sonra',q['reranked'])]:
                    st.markdown('**'+name+'**')
                    for i,c in enumerate(items[:3],1): st.write(f"{i}. {c['document_title']} · PDF {c['pdf_page']}");st.caption(c['text'])
            st.caption('Sıralama değişimi; genel doğruluk veya doğrulanmış ilgililik ölçüsü değildir.')
    else: st.info('Tamamlanmış reranker sıralama kaydı bulunamadı.')
    st.subheader('CPU / MPS reranking')
    perf=result_file('minilm_memory_performance.json') or {};runs=[r for r in perf.get('model_runs',[]) if r.get('status')=='completed' and r.get('mean_query_reranking_seconds') is not None]
    if runs:
        df=pd.DataFrame([{'Aygıt':r['actual_device'],'Ortalama 10 aday (ms)':round(r['mean_query_reranking_seconds']*1000,1)} for r in runs]).set_index('Aygıt');st.bar_chart(df);st.dataframe(df,width='stretch')
    else: st.info('CPU / MPS performans kaydı bulunamadı.')
    st.subheader('Structured Output')
    structured=result_file('generation_improvement_test.json')
    if structured:
        rows=[]
        for v in ('B','C','D'):
            group=[r for r in structured.get('runs',[]) if r.get('variant')==v and 'error' not in r]
            if group: rows.append({'Düzen':v,'Deneme':len(group),'Şemaya uygun':sum(bool(r.get('validation',{}).get('schema_valid')) for r in group)})
        if rows: st.dataframe(pd.DataFrame(rows),hide_index=True,width='stretch')
        st.caption('Şemaya uygunluk cevap doğruluğu değildir.')
    else: st.info('Structured Output deney kaydı bulunamadı.')
    st.subheader('8B donanım testi ve Oracle Context')
    llama=result_file('llama_model_performance.json') or {};smoke=next((a for a in llama.get('attempts',[]) if a.get('mode')=='initial_smoke' and a.get('status')=='completed'),None)
    if smoke:
        r=smoke['result'];st.write(f"8B kısa test: {r.get('eval_count','—')} token · {r.get('tokens_per_second',0):.1f} token/sn · kısa örnek")
        st.warning('8B kısa testten sonra yüksek swap-out nedeniyle kapsamlı karşılaştırma durduruldu.')
        stop=llama.get('safety_stop',{})
        if stop.get('swapout_bytes') is not None: st.caption(f"Kısa test aşamasında sistem genelindeki swap-out farkı: {stop['swapout_bytes']/1024**2:.1f} MiB. Bu değer tek başına modele atfedilemez.")
    else: st.info('8B kısa test sonucu bulunamadı.')
    oracle=result_file('oracle_context_test.json')
    if oracle:
        for a in oracle.get('attempts',[]):
            if a.get('status')=='completed':
                with st.expander(a['question']): st.write(a['result'].get('answer',''));st.caption('Oracle referansı provisional; model atfı ve kaynak uyumu ayrıca değerlendirilmelidir.')
    else: st.info('Oracle Context kaydı bulunamadı.')
    st.subheader('Durdurulan ve tamamlanmayan deneyler')
    bge=result_file('reranker_smoke_test.json') or {}
    if bge.get('status') == 'not_run_high_swap': st.info('BGE reranker, yüksek swap nedeniyle indirilmedi ve çalıştırılmadı.')
    generation=result_file('minilm_generation_comparison.json') or {}
    if generation.get('status') == 'stopped_memory_pressure': st.warning(f"MiniLM üretim karşılaştırması bellek baskısıyla durduruldu; {len(generation.get('results', []))} sonuç kaydedildi.")
    st.subheader('Bellek yönetimi')
    if perf.get('baseline_summary'):
        b=perf['baseline_summary']
        st.write(f"Ön örnekleme: {b.get('sampling_seconds',0):.1f} sn · swap-in ortalaması {b.get('swapin_mean_mib_s',0):.3f} MiB/sn · swap-out ortalaması {b.get('swapout_mean_mib_s',0):.3f} MiB/sn")
        st.caption('Bunlar geçmiş sistem ölçümleridir; güncel bellek durumu veya modelin tek başına tüketimi değildir.')
    else: st.info('Bellek örnekleme kaydı bulunamadı.')
