"""Etiketli geliştirme setiyle sıralama ölçümleri; bilinmeyeni sıfır saymaz."""
import math

def evaluate_ranking(ranked_ids,judgments,relevant_universe=None,complete_relevance=False):
    if not judgments: raise ValueError('İlgililik etiketleri olmadan metrik hesaplanmaz')
    if len(set(ranked_ids))!=len(ranked_ids): raise ValueError('Yinelenen aday kimliği')
    if any(item not in judgments for item in ranked_ids[:10]): raise ValueError('İlk 10 için eksik etiket var')
    if any(v not in (0,1,2) for v in judgments.values()): raise ValueError('Etiketler 0, 1 veya 2 olmalı')
    grades=[judgments[x] for x in ranked_ids[:10]]
    hit=any(v>0 for v in grades[:3]); precision=sum(v>0 for v in grades[:3])/3
    reciprocal=next((1/i for i,v in enumerate(grades,1) if v>0),0.0)
    dcg=sum((2**v-1)/math.log2(i+1) for i,v in enumerate(grades,1))
    ideal=sorted(judgments.values(),reverse=True)[:10]
    idcg=sum((2**v-1)/math.log2(i+1) for i,v in enumerate(ideal,1))
    result={'hit_rate_at_3':float(hit),'precision_at_3':precision,'mrr_at_10':reciprocal,
            'ndcg_at_10':dcg/idcg if idcg else None,'recall_at_3':None,'recall_at_10':None,
            'limitations':'Tek sorgu; nDCG ideal sırası yalnızca bilinen etiketlere dayanır.'}
    if complete_relevance:
        if relevant_universe is None: raise ValueError('Recall için tam ilgili küme gerekli')
        relevant=set(relevant_universe)
        if any(judgments.get(item)==0 for item in relevant if item in judgments): raise ValueError('İlgili küme ve etiketler çelişiyor')
        if relevant:
            result['recall_at_3']=len(set(ranked_ids[:3]) & relevant)/len(relevant)
            result['recall_at_10']=len(set(ranked_ids[:10]) & relevant)/len(relevant)
    return result

def run_comparison(output_dir):
    """Gelecekte izin verilen koşullarda aynı adayları iki sıralamayla kaydeder."""
    import csv,json,resource,time
    from pathlib import Path
    import torch
    from src.reranker import BGEReranker
    from src.config import RERANKER_MODEL
    from src.retriever import Retriever
    output_dir=Path(output_dir); output_dir.mkdir(parents=True,exist_ok=True)
    targets=[output_dir/'retrieval_comparison.csv',output_dir/'reranker_performance.json',output_dir/'reranker_smoke_test.json']
    if any(p.exists() for p in targets): raise FileExistsError('Var olan deney sonuçlarının üzerine yazılmaz; yeni çıktı klasörü seçin')
    # Check and load the reranker before the embedding model; guard may stop here.
    reranker=BGEReranker(batch_size=1); retriever=Retriever()
    draft=json.loads((Path(__file__).parent/'relevance_draft.json').read_text())
    rows=[]; all_results=[]
    for item in draft['queries']:
        q=item['question']; t=time.perf_counter(); original=retriever.search(q,top_k=10); retrieval=(time.perf_counter()-t)*1000
        t=time.perf_counter(); ranked=reranker.rerank(q,original); reranking=(time.perf_counter()-t)*1000
        entry={'question':q,'retrieval_ms':retrieval,'reranking_ms':reranking,'original_top3':original[:3],'reranked_top3':ranked[:3]}
        all_results.append(entry)
        for mode,arr in [('A',original),('B',ranked)]:
            for rank,c in enumerate(arr[:3],1):
                rows.append({'question':q,'method':mode,'rank':rank,'chunk_id':c['chunk_id'],'document_title':c['document_title'],
                    'pdf_page':c['pdf_page'],'printed_page':c['printed_page'],'cosine_similarity':c['similarity'],
                    'reranker_score':c.get('reranker_score',''),'text':c['text'],'retrieval_ms':retrieval,'reranking_ms':reranking if mode=='B' else ''})
    with targets[0].open('x',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    targets[1].write_text(json.dumps({'status':'completed','model': RERANKER_MODEL,'device':reranker.device,
        'model_load_seconds':reranker.load_seconds,'batch_size':reranker.batch_size,'python_peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        'mps_current_allocated_bytes':torch.mps.current_allocated_memory() if reranker.device=='mps' else None,
        'mps_driver_allocated_bytes':torch.mps.driver_allocated_memory() if reranker.device=='mps' else None,
        'queries':[{'question':r['question'],'retrieval_ms':r['retrieval_ms'],'reranking_ms':r['reranking_ms']} for r in all_results]},ensure_ascii=False,indent=2)+'\n')
    targets[2].write_text(json.dumps({'status':'completed','queries':all_results},ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--output-dir',required=True,help='Önceki sonuçları içermeyen klasör')
    args=parser.parse_args()
    run_comparison(args.output_dir)
