"""
Resume ranking module using cosine similarity.

Ranks resumes based on their similarity to a job description.
"""

import logging
from typing import Tuple

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)


class ResumeRanker:
    """Rank resumes based on similarity to job description using cosine similarity."""

    def __init__(self) -> None:
        """Initialize the ResumeRanker."""
        logger.debug("ResumeRanker initialized")

    def rank(
        self,
        job_vector,
        resume_vectors,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Rank resumes based on cosine similarity with job description.

        Args:
            job_vector: TF-IDF vector of job description
            resume_vectors: TF-IDF vectors of all resumes

        Returns:
            Tuple containing:
            - ranked_indices: Indices of resumes sorted by relevance (highest first)
            - scores: Similarity scores for all resumes

        Raises:
            ValueError: If vectors are invalid or empty
        """
        if job_vector is None or resume_vectors is None:
            raise ValueError("Vectors cannot be None")

        if resume_vectors.shape[0] == 0:
            raise ValueError("Resume vectors are empty")

        # Calculate cosine similarity
        scores = cosine_similarity(job_vector, resume_vectors)[0]

        # Rank in descending order (highest similarity first)
        ranked_indices = np.argsort(scores)[::-1]

        logger.info(
            f"Ranked {len(scores)} resumes. "
            f"Top score: {scores[ranked_indices[0]]:.4f}, "
            f"Bottom score: {scores[ranked_indices[-1]]:.4f}"
        )

        return ranked_indices, scores
