import argparse,json,sys
from .rag import AnswerEngine
from .llm import OllamaConnectionError,ContextLimitError

def main():
    parser=argparse.ArgumentParser(description='AERO-RAG terminal arayüzü')
    parser.add_argument('--mode',required=True,choices=['baseline','rag','reranked_rag','compare'])
    parser.add_argument('--include-reranker',action='store_true',help='compare modunda üçüncü yöntemi de çalıştır')
    parser.add_argument('--question',required=True)
    parser.add_argument('--structured',action='store_true',help='JSON Schema ile yapılandırılmış deneysel çıktı')
    parser.add_argument('--sequential',action='store_true',help='Modelleri sıralı, ayrı süreçlerde çalıştır')
    args=parser.parse_args(); engine=AnswerEngine()
    try:
        modes=['baseline','rag'] if args.mode=='compare' else [args.mode]
        if args.include_reranker:
            if args.mode!='compare': raise ValueError('--include-reranker yalnızca compare ile kullanılır')
            modes.append('reranked_rag')
        if args.sequential:
            if args.structured: raise ValueError('Sıralı yol Structured Output ile henüz desteklenmiyor')
            from .sequential import SequentialEngine
            sequential=SequentialEngine()
            results=[sequential.answer(args.question,mode) for mode in modes]
        else:
            results=[engine.answer_structured(args.question,mode) if args.structured else engine.answer(args.question,mode).to_dict() for mode in modes]
        print(json.dumps(results if args.mode=='compare' else results[0],ensure_ascii=False,indent=2))
    except (OllamaConnectionError,ContextLimitError,ValueError,RuntimeError) as exc:
        print(f'Hata: {exc}',file=sys.stderr); return 1
    return 0
if __name__=='__main__': raise SystemExit(main())
