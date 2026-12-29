"""Transparent keyword, semantic, and skill overlap scoring."""

from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable, Optional, Protocol

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class EmbeddingModel(Protocol):
    """Small interface implemented by SentenceTransformer and test doubles."""

    def encode(self, sentences: list[str], **kwargs: object) -> np.ndarray:
        ...


@dataclass(frozen=True)
class SimilarityWeights:
    """Configurable proportions for the overall matching score."""

    skill: float = 0.40
    semantic: float = 0.30
    keyword: float = 0.30

    def __post_init__(self) -> None:
        weights = (self.skill, self.semantic, self.keyword)
        if any(weight < 0 for weight in weights):
            raise ValueError("Similarity weights must be zero or greater.")
        if not np.isclose(sum(weights), 1.0):
            raise ValueError("Similarity weights must add up to 1.0.")


@dataclass(frozen=True)
class MatchScores:
    """All score components are on a 0 to 100 scale."""

    skill_match: float
    semantic_similarity: float
    keyword_similarity: float
    overall_score: float
    weights: SimilarityWeights

    @property
    def formula(self) -> str:
        return (
            f"({self.weights.skill:.0%} × skill match) + "
            f"({self.weights.semantic:.0%} × semantic similarity) + "
            f"({self.weights.keyword:.0%} × keyword similarity)"
        )


@lru_cache(maxsize=4)
def _load_sentence_transformer(model_name: str, device: str) -> EmbeddingModel:
    """Load one model per model/device pair and reuse it across comparisons."""
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as exc:
        raise RuntimeError(
            "Semantic matching needs sentence-transformers. Install project dependencies with "
            "python -m pip install -r requirements.txt."
        ) from exc
    return SentenceTransformer(model_name, device=device)


class SimilarityEngine:
    """Calculate TF-IDF, embedding, and technical skill overlap scores."""

    def __init__(
        self,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        device: str = "cpu",
        weights: Optional[SimilarityWeights] = None,
        embedder: Optional[EmbeddingModel] = None,
    ) -> None:
        self.model_name = model_name
        self.device = device
        self.weights = weights or SimilarityWeights()
        self._embedder = embedder

    @staticmethod
    def keyword_similarity(resume_text: str, job_text: str) -> float:
        """Return TF-IDF cosine similarity as a percentage from 0 to 100."""
        if not resume_text.strip() or not job_text.strip():
            return 0.0
        try:
            vectors = TfidfVectorizer(stop_words="english", ngram_range=(1, 2)).fit_transform(
                [resume_text, job_text]
            )
        except ValueError:  # Empty vocabulary, for example punctuation-only input.
            return 0.0
        return _percentage(cosine_similarity(vectors[0:1], vectors[1:2])[0, 0])

    def semantic_similarity(self, resume_text: str, job_text: str) -> float:
        """Return cosine similarity of sentence embeddings as a percentage.

        The model defaults to CPU. Pass device="cuda" to use a CUDA-capable GPU.
        Model weights download on first semantic comparison and then remain cached.
        """
        if not resume_text.strip() or not job_text.strip():
            return 0.0
        embedder = self._embedder or _load_sentence_transformer(self.model_name, self.device)
        embeddings = np.asarray(
            embedder.encode([resume_text, job_text], normalize_embeddings=True), dtype=float
        )
        if embeddings.ndim != 2 or embeddings.shape[0] != 2:
            raise ValueError("The embedding model must return one vector for each input text.")
        return _percentage(cosine_similarity(embeddings[0:1], embeddings[1:2])[0, 0])

    def compare(
        self,
        resume_text: str,
        job_text: str,
        resume_skills: Iterable[str],
        job_skills: Iterable[str],
    ) -> MatchScores:
        """Calculate the configured weighted score from the three components."""
        resume_skill_set = {skill.casefold() for skill in resume_skills}
        job_skill_set = {skill.casefold() for skill in job_skills}
        skill_score = (
            100.0 * len(resume_skill_set & job_skill_set) / len(job_skill_set)
            if job_skill_set
            else 0.0
        )
        semantic_score = self.semantic_similarity(resume_text, job_text)
        keyword_score = self.keyword_similarity(resume_text, job_text)
        overall = (
            self.weights.skill * skill_score
            + self.weights.semantic * semantic_score
            + self.weights.keyword * keyword_score
        )
        return MatchScores(
            skill_match=round(skill_score, 2),
            semantic_similarity=round(semantic_score, 2),
            keyword_similarity=round(keyword_score, 2),
            overall_score=round(overall, 2),
            weights=self.weights,
        )


def _percentage(cosine_score: float) -> float:
    """Clamp cosine values to the documented 0 to 100 presentation range."""
    return float(np.clip(cosine_score, 0.0, 1.0) * 100.0)
