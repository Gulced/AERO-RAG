import argparse,json,sys
from .rag import AnswerEngine
from .llm import OllamaConnectionError,ContextLimitError

def main():
    parser=argparse.ArgumentParser(description='AERO-RAG terminal arayüzü')
    parser.add_argument('--mode',required=True,choices=['baseline','rag','compare'])
    parser.add_argument('--question',required=True)
    parser.add_argument('--structured',action='store_true',help='JSON Schema ile yapılandırılmış deneysel çıktı')
    args=parser.parse_args(); engine=AnswerEngine()
    try:
        modes=['baseline','rag'] if args.mode=='compare' else [args.mode]
        results=[engine.answer_structured(args.question,mode) if args.structured else engine.answer(args.question,mode).to_dict() for mode in modes]
        print(json.dumps(results if args.mode=='compare' else results[0],ensure_ascii=False,indent=2))
    except (OllamaConnectionError,ContextLimitError,ValueError,RuntimeError) as exc:
        print(f'Hata: {exc}',file=sys.stderr); return 1
    return 0
if __name__=='__main__': raise SystemExit(main())
