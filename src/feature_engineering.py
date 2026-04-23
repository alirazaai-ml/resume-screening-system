"""
Feature engineering module for TF-IDF vectorization.

Converts text documents into numerical feature vectors using TF-IDF.
"""

import logging
from typing import List

from sklearn.feature_extraction.text import TfidfVectorizer

from .config import TFIDF_MAX_FEATURES, TFIDF_MIN_DF, TFIDF_MAX_DF

logger = logging.getLogger(__name__)


class TfidfVectorizerWrapper:
    """Wrapper around sklearn's TfidfVectorizer with configuration management."""

    def __init__(
        self,
        max_features: int = TFIDF_MAX_FEATURES,
        min_df: int = TFIDF_MIN_DF,
        max_df: float = TFIDF_MAX_DF,
    ) -> None:
        """
        Initialize the TF-IDF vectorizer.

        Args:
            max_features: Maximum number of features to extract
            min_df: Minimum document frequency for a term
            max_df: Maximum document frequency for a term
        """
        self.vectorizer = TfidfVectorizer(
            max_features=max_features,
            min_df=min_df,
            max_df=max_df,
            lowercase=True,
            token_pattern=r"(?u)\b\w\w+\b",  # Skip single characters
        )
        logger.info(
            f"TfidfVectorizer initialized with max_features={max_features}, "
            f"min_df={min_df}, max_df={max_df}"
        )

    def fit_transform(self, documents: List[str]):
        """
        Fit the vectorizer and transform documents.

        Args:
            documents: List of text documents to vectorize

        Returns:
            TF-IDF matrix (sparse matrix)
        """
        if not documents:
            raise ValueError("Cannot fit vectorizer with empty documents list")

        logger.debug(f"Fitting and transforming {len(documents)} documents")
        matrix = self.vectorizer.fit_transform(documents)
        logger.info(
            f"Created TF-IDF matrix with shape {matrix.shape} "
            f"({len(self.vectorizer.get_feature_names_out())} features)"
        )
        return matrix

    def transform(self, documents: List[str]):
        """
        Transform documents using fitted vectorizer.

        Args:
            documents: List of text documents to transform

        Returns:
            TF-IDF matrix (sparse matrix)
        """
        if not documents:
            raise ValueError("Cannot transform empty documents list")

        logger.debug(f"Transforming {len(documents)} documents")
        return self.vectorizer.transform(documents)
