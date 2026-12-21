"""v2 indeksi için metin temizliği: kenar satır numaraları ve dizin/içindekiler sayfaları."""
import re

# FAA-H-8083-2A taslak baskısında her satırın başında 5 haneli satır numarası bulunur.
_LINE_NUMBER = re.compile(r'^\s*\d{5}(?!\d)\s*', re.M)
_LEADER = re.compile(r'(\.{5,}|�{3,}|(?:\. ){5,})')
MIN_LEADER_LINES = 6


def is_navigation_page(text):
    """İçindekiler ve dizin sayfaları cevap kanıtı değildir."""
    return sum(1 for line in text.splitlines() if _LEADER.search(line)) >= MIN_LEADER_LINES


def clean_text(text):
    if is_navigation_page(text):
        return ''
    text = _LINE_NUMBER.sub('', text)
    text = _LEADER.sub(' ', text).replace('�', ' ')
    lines = [re.sub(r'[ \t]+', ' ', line).strip() for line in text.splitlines()]
    return '\n'.join(line for line in lines if line)
