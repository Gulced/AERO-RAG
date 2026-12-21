#!/bin/sh
# AERO-RAG'i tek tıkla başlatır (Finder'da çift tıklanabilir).
cd "$(dirname "$0")" || exit 1
export HF_HUB_OFFLINE=1
# Ollama kapalıysa uygulamayı açmayı dener.
curl -s -m 2 http://127.0.0.1:11434/api/version >/dev/null 2>&1 || { open -a Ollama 2>/dev/null; sleep 5; }
.venv/bin/python -m src.preflight --warm || { echo "Yukarıdaki eksikleri giderip tekrar çalıştırın."; read -r _; exit 1; }
echo "Arayüz: http://127.0.0.1:8501  (kapatmak için Ctrl+C)"
(sleep 3; open http://127.0.0.1:8501) &
exec .venv/bin/streamlit run app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true
