"""
Configuration settings for the Resume Screening System.
"""

from typing import Set

# TF-IDF Configuration
TFIDF_MAX_FEATURES = 5000
TFIDF_MIN_DF = 1  # Ignore terms appearing in < 1 document
TFIDF_MAX_DF = 1.0  # Ignore terms appearing in > 100% of documents

# Text Preprocessing Configuration
STOPWORDS: Set[str] = {
    "the", "is", "and", "in", "to", "of", "for", "on", "with",
    "a", "an", "at", "be", "by", "from", "it", "or", "that",
    "this", "as", "are", "was", "were", "been", "have", "has",
    "do", "does", "did", "will", "would", "could", "should",
    "can", "may", "might", "must", "shall"
}

# File Extensions
SUPPORTED_RESUME_FORMATS = {".pdf", ".docx"}

# Paths
DEFAULT_RESUME_FOLDER = "resumes"
DEFAULT_JOB_DESCRIPTION_PATH = "job_descriptions/job.txt"

# Logging
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
