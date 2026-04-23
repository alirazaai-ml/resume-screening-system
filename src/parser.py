"""
Resume parser module for extracting text from various file formats.
Supports PDF and DOCX formats with comprehensive error handling.
"""

import logging
from pathlib import Path
from typing import List, Tuple

import pdfplumber
from docx import Document

from .config import SUPPORTED_RESUME_FORMATS

logger = logging.getLogger(__name__)


class ResumeParser:
    """Parse resume files in various formats (PDF, DOCX)."""

    def extract_text_from_pdf(self, file_path: Path) -> str:
        """
        Extract text from a PDF file.

        Args:
            file_path: Path to the PDF file

        Returns:
            Extracted text from the PDF

        Raises:
            IOError: If PDF cannot be read
        """
        text = ""
        try:
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text() or ""
                    text += page_text + "\n"
            logger.debug(f"Successfully extracted text from PDF: {file_path}")
        except Exception as e:
            logger.error(f"Failed to read PDF {file_path}: {e}")
            raise IOError(f"Cannot read PDF file {file_path}: {str(e)}")
        return text.strip()

    def extract_text_from_docx(self, file_path: Path) -> str:
        """
        Extract text from a DOCX file.

        Args:
            file_path: Path to the DOCX file

        Returns:
            Extracted text from the DOCX

        Raises:
            IOError: If DOCX cannot be read
        """
        text = ""
        try:
            doc = Document(file_path)
            for para in doc.paragraphs:
                text += para.text + "\n"
            logger.debug(f"Successfully extracted text from DOCX: {file_path}")
        except Exception as e:
            logger.error(f"Failed to read DOCX {file_path}: {e}")
            raise IOError(f"Cannot read DOCX file {file_path}: {str(e)}")
        return text.strip()

    def parse_resume(self, file_path: Path) -> str:
        """
        Parse a resume file and extract text.

        Args:
            file_path: Path to the resume file

        Returns:
            Extracted text from the resume

        Raises:
            ValueError: If file format is not supported
            IOError: If file cannot be read
        """
        file_path = Path(file_path)

        if file_path.suffix.lower() == ".pdf":
            return self.extract_text_from_pdf(file_path)
        elif file_path.suffix.lower() == ".docx":
            return self.extract_text_from_docx(file_path)
        else:
            raise ValueError(
                f"Unsupported file format: {file_path.suffix}. "
                f"Supported formats: {SUPPORTED_RESUME_FORMATS}"
            )

    def parse_multiple(self, folder_path: Path) -> List[str]:
        """
        Parse all resume files in a folder.

        Args:
            folder_path: Path to folder containing resume files

        Returns:
            List of extracted texts from all valid resume files
        """
        parsed_resumes = self.parse_multiple_with_metadata(folder_path)
        return [text for _, text in parsed_resumes]

    def parse_multiple_with_metadata(self, folder_path: Path) -> List[Tuple[str, str]]:
        """
        Parse all resume files in a folder and keep filename metadata.

        Args:
            folder_path: Path to folder containing resume files

        Returns:
            List of tuples in the form (filename, extracted_text)
        """
        folder_path = Path(folder_path)
        parsed: List[Tuple[str, str]] = []

        for file in sorted(folder_path.iterdir()):
            if file.is_file() and file.suffix.lower() in SUPPORTED_RESUME_FORMATS:
                try:
                    text = self.parse_resume(file)
                    if text:
                        parsed.append((file.name, text))
                        logger.info(f"Parsed resume: {file.name}")
                    else:
                        logger.warning(f"Resume file is empty: {file.name}")
                except Exception as e:
                    logger.warning(f"Skipped resume {file.name}: {e}")
                    continue

        return parsed
