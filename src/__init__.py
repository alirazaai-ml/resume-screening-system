"""
Resume Screening System - A professional resume screening application.

This package provides utilities for parsing resumes, preprocessing text,
extracting features, and ranking resumes against job descriptions.
"""

__version__ = "1.0.0"
__author__ = "Your Name"
__description__ = "Automated Resume Screening System using TF-IDF and Cosine Similarity"

from .model import ResumeScreeningSystem

__all__ = ["ResumeScreeningSystem"]
