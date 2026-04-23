"""
Text preprocessing module for cleaning and normalizing text data.

Handles lowercasing, special character removal, tokenization, and stopword removal.
"""

import logging
import re
from typing import List

from .config import STOPWORDS

logger = logging.getLogger(__name__)


class TextPreprocessor:
    """Clean and preprocess text documents for NLP tasks."""

    def __init__(self, custom_stopwords: set = None) -> None:
        """
        Initialize the text preprocessor.

        Args:
            custom_stopwords: Optional set of custom stopwords to use
        """
        self.stopwords = custom_stopwords if custom_stopwords else STOPWORDS
        logger.debug(f"TextPreprocessor initialized with {len(self.stopwords)} stopwords")

    def clean_text(self, text: str) -> str:
        """
        Clean and preprocess a single text document.

        Steps:
        1. Convert to lowercase
        2. Remove non-alphabetic characters
        3. Tokenize into words
        4. Remove stopwords
        5. Join tokens back together

        Args:
            text: Raw text to process

        Returns:
            Cleaned and preprocessed text
        """
        if not text:
            logger.warning("Empty text provided for cleaning")
            return ""

        # Convert to lowercase
        text = text.lower()

        # Remove non-alphabetic characters (keep spaces)
        text = re.sub(r"[^a-z\s]", " ", text)

        # Tokenize
        tokens = text.split()

        # Remove stopwords and empty tokens
        tokens = [
            word for word in tokens
            if word and word not in self.stopwords
        ]

        result = " ".join(tokens)
        logger.debug(f"Cleaned text: {len(text.split())} tokens → {len(tokens)} tokens")

        return result

    def process_documents(self, documents: List[str]) -> List[str]:
        """
        Process multiple documents.

        Args:
            documents: List of raw text documents

        Returns:
            List of cleaned and preprocessed documents
        """
        if not documents:
            logger.warning("No documents provided for processing")
            return []

        processed = [self.clean_text(doc) for doc in documents]
        logger.info(f"Processed {len(documents)} documents")

        return processed
