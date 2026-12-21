"""Canlı asistanın güvenlik kapısı. Hata halinde sessizce geçilmez (fail-closed)."""
from .security.content_safety import enforce
from .security.firewall_adapter import scan_local
from .security.schemas import SecurityStop

# Llama Guard sarmalayıcısı 2048 baytı aşan girdiyi reddeder; metin kesilmeden parçalanır.
_GUARD_LIMIT = 1800


def split_for_guard(question, text, limit=_GUARD_LIMIT):
    room = limit - len(question.encode('utf-8'))
    parts, current = [], ''
    for word in text.split():
        candidate = f'{current} {word}'.strip()
        if current and len(candidate.encode('utf-8')) > room:
            parts.append(current)
            current = word
        else:
            current = candidate
    return parts + ([current] if current else [])


class SafetyGate:
    """full=False: yerel kural taraması. full=True: ek olarak Prompt Guard 2 ve Llama Guard 3."""

    def __init__(self, full=False, rules=scan_local, prompt_guard=None, content_guard=None):
        self.full = full
        self.rules = rules
        self.prompt_guard = prompt_guard
        self.content_guard = content_guard
        self.results = []

    def _record(self, result, phase, scanner):
        entry = {'phase': phase, 'scanner': scanner, 'decision': result.get('decision', 'ERROR'),
                 'reason': result.get('reason', ''), 'categories': result.get('categories', []),
                 'score': result.get('malicious_score')}
        self.results.append(entry)
        if entry['decision'] != 'ALLOW':
            raise SecurityStop(entry)

    def check_input(self, question):
        self.results = []
        self._record(self.rules(question, 'question'), 'question', 'LlamaFirewall kuralları')
        if not self.full:
            return
        self._prompt_scan([{'text': question}], 'question')
        self._content_scan(question, None, 'input')

    def check_sources(self, sources):
        for source in sources:
            self._record(self.rules(source['text'], 'source'), f"source {source['source_id']}", 'LlamaFirewall kuralları')
        if self.full:
            self._prompt_scan([{'text': s['text'], 'source_id': s['source_id']} for s in sources], 'sources')

    def check_output(self, question, texts):
        if self.full:
            for part in split_for_guard(question, ' '.join(t for t in texts if t)):
                self._content_scan(question, part, 'output')

    def _prompt_scan(self, items, phase):
        try:
            scan = self.prompt_guard
            if scan is None:
                from .security.prompt_guard import scan
            found = scan(items)['items']
            if len(found) != len(items):
                raise ValueError('Eksik tarama')
        except Exception as exc:
            raise SecurityStop({'decision': 'UNAVAILABLE', 'phase': phase, 'reason': f'Prompt Guard çalışmadı: {exc}'}) from exc
        for item in found:
            self._record(item, phase, 'Prompt Guard 2')

    def _content_scan(self, question, answer, phase):
        try:
            classify = self.content_guard
            if classify is None:
                from .security.llama_guard import classify
            result = classify(question, answer)
            enforce(result, phase)
        except SecurityStop as stop:
            self.results.append({'phase': phase, 'scanner': 'Llama Guard 3', **stop.result})
            raise
        except Exception as exc:
            raise SecurityStop({'decision': 'UNAVAILABLE', 'phase': phase, 'reason': f'Llama Guard çalışmadı: {exc}'}) from exc
        self.results.append({'phase': phase, 'scanner': 'Llama Guard 3', 'decision': 'ALLOW', 'reason': '', 'categories': []})
