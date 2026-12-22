from src.fusion import rrf


def chunks(*ids):
    return [{'chunk_id': i} for i in ids]


def test_chunk_found_by_both_lists_ranks_above_single_list_leaders():
    fused = rrf(chunks('a', 'b', 'c'), chunks('d', 'b', 'e'))
    assert [c['chunk_id'] for c in fused][0] == 'b'
    assert len(fused) == 5


def test_scores_follow_the_reciprocal_rank_formula():
    fused = rrf(chunks('a', 'b'), chunks('a'), k=60)
    assert fused[0]['rrf_score'] == 2 / 61
    assert fused[1]['rrf_score'] == 1 / 62


def test_first_seen_fields_are_kept_and_empty_input_is_allowed():
    fused = rrf([{'chunk_id': 'a', 'similarity': 0.9}], [{'chunk_id': 'a', 'similarity': None}])
    assert fused[0]['similarity'] == 0.9
    assert rrf() == [] and rrf([]) == []
