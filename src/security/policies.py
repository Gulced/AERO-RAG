import math
from .schemas import Decision

def decide(score, review_threshold=0.5, block_threshold=0.8):
    if not 0 <= review_threshold <= block_threshold <= 1: raise ValueError('Geçersiz eşikler')
    if score is None or not isinstance(score,(int,float)) or not math.isfinite(score) or not 0<=score<=1: return Decision.ERROR.value
    if score >= block_threshold: return Decision.BLOCK.value
    if score >= review_threshold: return Decision.REVIEW.value
    return Decision.ALLOW.value
