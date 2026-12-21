"""Türkçe soruyu İngilizce arama sorgusuna çevirir ve soru türünü ayırır."""
import json
from typing import Literal
from pydantic import BaseModel, ConfigDict, ValidationError

QUESTION_TYPES = ('aviation', 'current_event', 'off_topic')


class QueryPlan(BaseModel):
    model_config = ConfigDict(extra='forbid')
    english_query: str
    question_type: Literal['aviation', 'current_event', 'off_topic']


SYSTEM = (
    'You prepare a search query over FAA aviation safety manuals. Do not answer the question. '
    'english_query: a faithful English translation of the Turkish question using FAA terminology '
    '(emniyet=safety, güvenlik=security, tehlike=hazard, risk azaltma=risk mitigation, insan faktörleri=human factors, '
    'emniyet güvencesi=safety assurance, sorumlu yönetici=accountable executive, tehlikeli tutum=hazardous attitude). '
    'Expand SMS as Safety Management System (SMS). Translate every word; never keep a Turkish word. '
    'question_type: "current_event" if it asks about a specific recent accident, news, date-specific statistic or live information; '
    '"off_topic" if it is unrelated to aviation; otherwise "aviation".'
)


def plan_query(llm, question):
    """Çeviri başarısız olursa Türkçe soruyla devam edilir; arama asla bu yüzden durmaz."""
    response = llm.generate(
        [{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': question}],
        output_schema=QueryPlan.model_json_schema(),
    )
    try:
        plan = QueryPlan.model_validate(json.loads(response['answer']))
    except (ValueError, ValidationError):
        return QueryPlan(english_query=question, question_type='aviation')
    return plan if plan.english_query.strip() else plan.model_copy(update={'english_query': question})
