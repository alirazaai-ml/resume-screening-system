"""
Main Resume Screening System module.

This module orchestrates the entire resume screening pipeline including
parsing, preprocessing, feature extraction, and ranking.
"""

import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Sequence, Tuple

from src.parser import ResumeParser
from src.preprocessing import TextPreprocessor
from src.feature_engineering import TfidfVectorizerWrapper
from src.ranking import ResumeRanker
from .config import DEFAULT_RESUME_FOLDER, DEFAULT_JOB_DESCRIPTION_PATH

logger = logging.getLogger(__name__)


@dataclass
class ScreeningResult:
    """Container for resume ranking outputs and metadata."""

    ranked_indices: List[int]
    scores: List[float]
    resume_filenames: List[str]
    resume_texts: List[str] = field(default_factory=list)
    job_text: str = ""


class ResumeScreeningSystem:
    """
    Main system for screening and ranking resumes against a job description.

    This class coordinates the entire pipeline:
    1. Parse resumes from various formats (PDF, DOCX)
    2. Parse job description
    3. Preprocess all documents
    4. Extract TF-IDF features
    5. Rank resumes using cosine similarity
    """

    def __init__(self) -> None:
        """Initialize the Resume Screening System with all components."""
        self.parser = ResumeParser()
        self.preprocessor = TextPreprocessor()
        self.vectorizer = TfidfVectorizerWrapper()
        self.ranker = ResumeRanker()
        logger.info("ResumeScreeningSystem initialized successfully")

    def run(
            self,
            resume_folder: str = DEFAULT_RESUME_FOLDER,
            job_description_path: str = DEFAULT_JOB_DESCRIPTION_PATH,
    ) -> Tuple:
        """
        Execute the complete resume screening pipeline.

        Args:
            resume_folder: Path to folder containing resume files (PDF/DOCX)
            job_description_path: Path to job description text file

        Returns:
            Tuple[np.ndarray, np.ndarray]: Ranked indices and their scores

        Raises:
            FileNotFoundError: If resume folder or job description not found
            ValueError: If no valid resumes found or invalid inputs provided
        """
        result = self.run_detailed(
            resume_folder=resume_folder,
            job_description_path=job_description_path,
        )
        return result.ranked_indices, result.scores

    def run_detailed(
        self,
        resume_folder: str = DEFAULT_RESUME_FOLDER,
        job_description_path: str = DEFAULT_JOB_DESCRIPTION_PATH,
    ) -> ScreeningResult:
        """
        Execute the complete pipeline and return ranking metadata.

        Returns:
            ScreeningResult containing ranking indices, scores, and filenames
        """
        logger.info("Starting resume screening pipeline...")

        resume_folder = Path(resume_folder)
        job_description_path = Path(job_description_path)

        # Validate input paths
        if not resume_folder.exists():
            raise FileNotFoundError(f"Resume folder not found: {resume_folder}")
        if not job_description_path.exists():
            raise FileNotFoundError(f"Job description file not found: {job_description_path}")

        logger.info(f"Loading resumes from: {resume_folder}")

        # Step 1: Parse resumes
        parsed_resumes = self.parser.parse_multiple_with_metadata(resume_folder)
        if not parsed_resumes:
            raise ValueError(
                f"No valid resumes found in {resume_folder}. "
                "Supported formats: PDF, DOCX"
            )
        resume_filenames = [filename for filename, _ in parsed_resumes]
        resumes = [text for _, text in parsed_resumes]
        logger.info(f"Successfully parsed {len(resumes)} resumes")

        # Step 2: Parse job description
        logger.info(f"Loading job description from: {job_description_path}")
        try:
            job_text = job_description_path.read_text(encoding="utf-8")
            if not job_text.strip():
                raise ValueError("Job description file is empty")
        except Exception as e:
            logger.error(f"Failed to read job description: {e}")
            raise

        return self.run_from_documents(
            resume_filenames=resume_filenames,
            resume_texts=resumes,
            job_text=job_text,
        )

    def run_from_documents(
        self,
        resume_filenames: Sequence[str],
        resume_texts: Sequence[str],
        job_text: str,
    ) -> ScreeningResult:
        """Rank resumes from in-memory texts (used by web uploads and tests)."""
        if len(resume_filenames) != len(resume_texts):
            raise ValueError("resume_filenames and resume_texts must have the same length")
        if not resume_texts:
            raise ValueError("At least one resume is required")
        if not job_text or not job_text.strip():
            raise ValueError("Job description cannot be empty")

        # Step 3: Preprocess documents
        logger.info("Preprocessing documents...")
        processed_resumes = self.preprocessor.process_documents(list(resume_texts))
        processed_job = self.preprocessor.clean_text(job_text)

        if not processed_job:
            raise ValueError("Job description is empty after preprocessing")

        # Step 4: Combine and vectorize for TF-IDF
        logger.info("Extracting TF-IDF features...")
        all_docs = processed_resumes + [processed_job]
        tfidf_matrix = self.vectorizer.fit_transform(all_docs)

        # Separate job vector from resume vectors
        resume_vectors = tfidf_matrix[:-1]
        job_vector = tfidf_matrix[-1]

        # Step 5: Rank resumes
        logger.info("Ranking resumes...")
        ranked_indices, scores = self.ranker.rank(job_vector, resume_vectors)
        logger.info("Resume screening completed successfully")

        return ScreeningResult(
            ranked_indices=ranked_indices.tolist(),
            scores=scores.tolist(),
            resume_filenames=list(resume_filenames),
            resume_texts=list(resume_texts),
            job_text=job_text,
        )
