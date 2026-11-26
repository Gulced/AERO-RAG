from dataclasses import dataclass,asdict

@dataclass(frozen=True)
class VisualAnalysis:
    model: str
    revision: str
    document_id: str
    pdf_page: int
    printed_page: str
    image_sha256: str
    pdf_sha256: str
    description: str
    elapsed_seconds: float
    human_review: str='not_reviewed'
    def as_dict(self):
        if not self.description.strip():raise ValueError('Boş model açıklaması geçerli değildir')
        return asdict(self)
