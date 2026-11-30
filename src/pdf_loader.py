"""Sayfa sınırlarını koruyan, muhafazakâr PDF metin çıkarımı."""
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import re
import pymupdf

@dataclass
class Page:
    document_id: str
    document_title: str
    filename: str
    source_url: str
    pdf_page: int
    printed_page: str
    text: str
    has_visual_content: bool

_PAGE = re.compile(r'^(?:[ivxlcdm]+|\d{1,3}-\d{1,3}|[A-Z]-\d{1,3})$', re.I)

def _lines(page):
    return [re.sub(r'[ \t]+', ' ', line).strip() for line in page.get_text('text', sort=True).splitlines() if line.strip()]

def _printed_page(lines, page):
    # Printed markers occur near page edges; do not infer page labels or offsets.
    raw = [x.strip() for x in page.get_text('text').splitlines() if x.strip()]
    candidates = [x for x in raw[:6] + raw[-6:] if _PAGE.fullmatch(x)]
    unique = list(dict.fromkeys(candidates))
    return unique[0] if len(unique) == 1 else ''

def load_pdf(path: Path, source: dict):
    with pymupdf.open(path) as doc:
        if not doc.is_pdf or doc.needs_pass or doc.is_repaired:
            raise ValueError(f'PDF açılamıyor veya onarım/parola gerekiyor: {path.name}')
        all_lines = [_lines(p) for p in doc]
        # Only short, recurring edge lines are candidates; never remove body text.
        frequency = Counter(line for lines in all_lines for line in set(lines[:4] + lines[-4:]) if 3 <= len(line) <= 100)
        repeated = {line for line, n in frequency.items() if n >= max(3, int(len(doc) * .25))}
        pages=[]
        for i, (p, lines) in enumerate(zip(doc, all_lines)):
            printed = _printed_page(lines, p)
            if source['document_id'] == 'faa_risk_management_faa_h_8083_2a' and len(lines) <= 2:
                lines = [re.sub(r'^(?:\d+-\d+|[A-Z]-\d+|[ivxlcdm]+)\s+', '', line, flags=re.I) for line in lines]
                lines = [line for line in lines if line != 'Risk Management Handbook (FAA-H-8083-2A)']
            cleaned=[]
            for j,line in enumerate(lines):
                edge = j < 4 or j >= len(lines)-4
                if edge and (line in repeated or _PAGE.fullmatch(line)):
                    continue
                cleaned.append(line)
            text='\n'.join(cleaned).strip()
            # A figure caption is retained; pages consisting only of repeated headers are excluded.
            if len(re.sub(r'[^\w]', '', text)) < 20:
                text = ''
            visual = bool(p.get_images() or any(b['type'] == 1 for b in p.get_text('dict')['blocks']) or p.get_drawings())
            pages.append(Page(source['document_id'],source['title'],path.name,source['source_url'],i+1,printed,text,visual))
        return pages
