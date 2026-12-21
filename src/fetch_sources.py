"""python -m src.fetch_sources: eksik FAA PDF'lerini resmî adresinden indirir ve SHA-256 doğrular."""
import hashlib
import json

import httpx

from .config import SOURCES, PDF_DIR


def main():
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    for source in json.loads(SOURCES.read_text(encoding='utf-8')):
        target = PDF_DIR / source['filename']
        if not target.exists():
            print('İndiriliyor:', source['download_url'])
            response = httpx.get(source['download_url'], follow_redirects=True, timeout=120)
            response.raise_for_status()
            content = response.content
        else:
            content = target.read_bytes()
        if hashlib.sha256(content).hexdigest() != source['sha256']:
            raise SystemExit(f"{source['filename']}: SHA-256 uyuşmuyor. FAA belgeyi güncellemiş olabilir; dosya kaydedilmedi.")
        if not target.exists():
            target.write_bytes(content)
        print('Doğrulandı:', source['filename'])


if __name__ == '__main__':
    main()
