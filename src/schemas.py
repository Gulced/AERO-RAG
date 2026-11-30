"""Üretim sonuçlarının serileştirilebilir yapısı."""
from dataclasses import asdict, dataclass, field
from typing import Any

@dataclass
class GenerationResult:
    question: str
    mode: str
    model: str
    answer: str = ''
    retrieved_chunks: list[dict] = field(default_factory=list)
    selected_chunks: list[dict] = field(default_factory=list)
    citations: list[dict] = field(default_factory=list)
    invalid_citations: list[str] = field(default_factory=list)
    citation_validation_status: str = 'not_applicable'
    retrieval_latency_ms: float = 0.0
    reranking_latency_ms: float = 0.0
    generation_latency_ms: float = 0.0
    total_latency_ms: float = 0.0
    prompt_eval_count: int | None = None
    eval_count: int | None = None
    generation_parameters: dict[str, Any] = field(default_factory=dict)
    context_estimate: dict[str, Any] = field(default_factory=dict)
    notice: str = ''
    def to_dict(self): return asdict(self)
