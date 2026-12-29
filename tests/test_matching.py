"""Tests for reproducible hybrid match calculations."""

import numpy as np
import pytest

from app.services.similarity_engine import SimilarityEngine, SimilarityWeights


class FixedEmbedder:
    """Deterministic local embedding stand-in for unit tests."""

    def encode(self, sentences: list[str], **kwargs: object) -> np.ndarray:
        return np.array([[1.0, 0.0], [1.0, 0.0]])


def test_keyword_similarity_is_bounded_and_reproducible() -> None:
    score = SimilarityEngine.keyword_similarity(
        "Python developer builds APIs", "Python developer builds APIs"
    )
    assert score == pytest.approx(100.0)
    assert SimilarityEngine.keyword_similarity("Python", "financial accounting") == 0.0
    assert SimilarityEngine.keyword_similarity("", "Python role") == 0.0


def test_semantic_similarity_uses_injected_embedding_model() -> None:
    engine = SimilarityEngine(embedder=FixedEmbedder())
    assert engine.semantic_similarity("resume text", "job text") == pytest.approx(100.0)


def test_overall_score_uses_documented_weights() -> None:
    engine = SimilarityEngine(embedder=FixedEmbedder())
    scores = engine.compare(
        "Python SQL API developer", "Python SQL API role", ["Python", "SQL"], ["Python", "SQL", "Docker"]
    )
    assert scores.skill_match == pytest.approx(200 / 3, abs=0.01)
    assert scores.semantic_similarity == pytest.approx(100.0)
    expected = 0.40 * scores.skill_match + 0.30 * 100.0 + 0.30 * scores.keyword_similarity
    assert scores.overall_score == pytest.approx(round(expected, 2))
    assert "40%" in scores.formula


def test_similarity_weights_must_sum_to_one() -> None:
    with pytest.raises(ValueError, match="add up to 1.0"):
        SimilarityWeights(skill=0.5, semantic=0.3, keyword=0.3)
