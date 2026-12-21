"""python -m src.preflight [--warm]: sunum öncesi her bileşeni kontrol eder."""
import argparse
import re
import subprocess

import httpx

from .config import (ASSISTANT_MODEL, ASSISTANT_PARAMETERS, ASSISTANT_KEEP_ALIVE, DB_DIR_V2, MODEL, OLLAMA_HOST,
                     RERANKER_MODEL)
from .security.prompt_guard import MODEL as PROMPT_GUARD, REVISION as PROMPT_GUARD_REVISION
from .verification.nli_verifier import MODEL as NLI_MODEL, REVISION as NLI_REVISION


def cached(repo, revision=None):
    from huggingface_hub import try_to_load_from_cache
    return isinstance(try_to_load_from_cache(repo, 'config.json', revision=revision), str)


MIN_FREE_PERCENT = 55


def free_percent():
    try:
        out = subprocess.run(['memory_pressure'], capture_output=True, text=True, check=True).stdout
        return int(re.search(r'free percentage:\s*(\d+)%', out).group(1))
    except (OSError, subprocess.CalledProcessError, AttributeError):
        return None


def main(warm=False):
    failures = []

    def check(label, ok, fix, required=True):
        print(('  ✔ ' if ok else '  ✘ ' if required else '  – ') + label + ('' if ok else f'  →  {fix}'))
        if not ok and required:
            failures.append(label)

    print('AERO-RAG ön kontrol')
    try:
        tags = httpx.get(OLLAMA_HOST + '/api/tags', timeout=3, trust_env=False).json()
        models = {m['name'] for m in tags['models']}
    except (httpx.HTTPError, ValueError, KeyError):
        models = None
    check('Ollama çalışıyor', models is not None, 'Ollama uygulamasını açın')
    if models is not None:
        check('Asistan modeli kurulu', ASSISTANT_MODEL in models, f'ollama pull {ASSISTANT_MODEL}')
        check('Llama Guard kurulu (Tam Korumalı Mod)', 'llama-guard3:1b' in models, 'ollama pull llama-guard3:1b', False)
    check('Temiz indeks hazır', (DB_DIR_V2 / 'index_manifest.json').exists(), 'python -m src.ingest --clean')
    check('Embedding modeli önbellekte', cached(MODEL), f'huggingface-cli download {MODEL}')
    check('Reranker önbellekte', cached(RERANKER_MODEL), f'huggingface-cli download {RERANKER_MODEL}')
    check('Prompt Guard önbellekte (Tam Korumalı Mod)', cached(PROMPT_GUARD, PROMPT_GUARD_REVISION),
          'Meta erişim onayı gerekir; bkz. docs/prompt_guard.md', False)
    check('NLI modeli önbellekte (atıf kontrolü düğmesi)', cached(NLI_MODEL, NLI_REVISION),
          'bkz. docs/answer_verification.md', False)
    free = free_percent()
    if free is not None:
        check(f'Boş bellek %{free}', free >= MIN_FREE_PERCENT,
              'Safari/Chrome, Spotify ve diğer ağır uygulamaları kapatın; yoksa cevaplar dakikalar sürebilir', False)
    if warm and not failures:
        print('Model belleğe yükleniyor…')
        httpx.post(OLLAMA_HOST + '/api/generate', trust_env=False, timeout=180,
                   json={'model': ASSISTANT_MODEL, 'keep_alive': ASSISTANT_KEEP_ALIVE,
                         'options': {'num_ctx': ASSISTANT_PARAMETERS['num_ctx']}}).raise_for_status()
        print('  ✔ Model hazır')
    print('Sonuç: ' + ('HAZIR' if not failures else 'EKSİK: ' + ', '.join(failures)))
    return 1 if failures else 0


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--warm', action='store_true', help='asistan modelini önceden belleğe yükle')
    raise SystemExit(main(parser.parse_args().warm))
