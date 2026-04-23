# Resume Screening System — Project Overview

## 1) What this project is

The **Resume Screening System** is a Python-based application that ranks resumes against a job description and presents the results in both a command-line workflow and an interactive Streamlit dashboard.

It is built around a simple but effective NLP pipeline:

1. **Read resume files** from a folder or uploads
2. **Extract text** from PDF and DOCX documents
3. **Clean and preprocess** the text
4. **Convert text to TF-IDF vectors**
5. **Compute cosine similarity** between each resume and the job description
6. **Rank candidates** by match score
7. **Visualize and export** the results as charts, tables, and CSV files

This is not a deep-learning ATS replacement. It is a lightweight, interpretable matching system that is easy to understand, extend, and demo.

---

## 2) High-level architecture

### Main pipeline

`resumes/job input → parsing → preprocessing → TF-IDF vectorization → cosine similarity ranking → visualization/output`

### Main interfaces

- **CLI app**: `app/main.py`
- **Web app**: `app/web.py`

### Core logic modules

- `src/parser.py` — extract text from files
- `src/preprocessing.py` — normalize and clean text
- `src/feature_engineering.py` — build TF-IDF vectors
- `src/ranking.py` — score and rank resumes
- `src/visualization.py` — create plots and CSV exports
- `src/model.py` — orchestrates the full pipeline
- `src/config.py` — stores defaults and configuration values

---

## 3) What each file does

## Root files

### `README.md`

The short project introduction.

It explains:
- what the system does
- the main features
- how to install dependencies
- how to run the CLI app
- how to run the Streamlit dashboard
- what output files are generated

### `requirements.txt`

Lists the Python dependencies needed by the project.

Important packages include:
- `pdfplumber` for PDF text extraction
- `python-docx` for DOCX text extraction
- `scikit-learn` for TF-IDF and cosine similarity
- `numpy` and `pandas` for data handling
- `matplotlib` for charts
- `streamlit` for the web dashboard
- `pytest` and `pytest-cov` for testing support

### `PROJECT_OVERVIEW.md`  
(This file)

A detailed reference explaining the project structure, execution flow, file responsibilities, and maturity level.

---

## `app/` folder

### `app/main.py`

This is the **command-line entry point**.

What it does:
- parses command-line arguments
- loads the screening system
- runs the pipeline using local folders/files
- prints the top-ranked resumes to the console
- saves the ranking plot to `outputs/ranking_plot.png`
- optionally saves the CSV report to `outputs/ranking_results.csv`

Key CLI options:
- `--resumes` — folder containing resumes
- `--job` — job description text file
- `--top-k` — number of top resumes to show
- `--output-dir` — output folder for artifacts
- `--show-plot` — open the plot window
- `--skip-plot` — disable plot creation
- `--save-csv` — write a CSV report

### `app/web.py`

This is the **Streamlit dashboard**.

It provides two input modes:

1. **Local Paths mode**
   - uses existing local resumes and job description files
   - good for development and reproducible demos

2. **Upload Files mode**
   - uploads PDF/DOCX resumes
   - uploads a job description file or allows pasted text
   - previews uploaded PDFs directly inside the dashboard

What the dashboard shows:
- ranked table of resumes
- match-score summary cards
- top resume cards with snippets and keyword chips
- job summary panel in the sidebar
- bar chart of ranking scores
- score trend chart
- CSV download button

It also contains a custom theme for a more polished UI.

---

## `src/` folder

### `src/config.py`

Central configuration file.

It defines:
- TF-IDF settings
  - `TFIDF_MAX_FEATURES = 5000`
  - `TFIDF_MIN_DF = 1`
  - `TFIDF_MAX_DF = 1.0`
- a custom stopword set
- supported resume formats: `.pdf`, `.docx`
- default paths:
  - `resumes`
  - `job_descriptions/job.txt`
- logging format and log level

This file keeps the rest of the project clean by storing values in one place.

### `src/parser.py`

Handles text extraction from resume files.

Main responsibilities:
- read text from PDF files using `pdfplumber`
- read text from DOCX files using `python-docx`
- reject unsupported file types
- scan a folder and parse all valid resume files
- preserve filenames together with extracted text

Important functions/classes:
- `ResumeParser.extract_text_from_pdf()`
- `ResumeParser.extract_text_from_docx()`
- `ResumeParser.parse_resume()`
- `ResumeParser.parse_multiple()`
- `ResumeParser.parse_multiple_with_metadata()`

### `src/preprocessing.py`

Cleans and normalizes raw text before vectorization.

Processing steps:
- lowercase all text
- remove non-alphabetic characters
- tokenize by whitespace
- remove stopwords
- join tokens back into cleaned text

Important class:
- `TextPreprocessor`

This step reduces noise and makes the TF-IDF representation more meaningful.

### `src/feature_engineering.py`

Converts cleaned text into numerical features using TF-IDF.

Important class:
- `TfidfVectorizerWrapper`

What it does:
- wraps scikit-learn’s `TfidfVectorizer`
- applies the project’s configuration values
- fits the vectorizer on resume and job documents together
- returns a sparse TF-IDF matrix

Why it matters:
- TF-IDF measures how important a term is in a document relative to the collection
- it helps highlight words that are useful for matching resumes to the job description

### `src/ranking.py`

Scores and ranks resumes.

Important class:
- `ResumeRanker`

Logic:
- compute cosine similarity between the job description vector and each resume vector
- order resumes from highest score to lowest score

Output:
- ranked indices
- similarity scores for all candidates

This is the core matching algorithm of the project.

### `src/model.py`

This is the **orchestration layer** and the heart of the system.

Important pieces:
- `ScreeningResult` dataclass
- `ResumeScreeningSystem`

What it does:
1. validates input paths or in-memory documents
2. parses resume files
3. reads the job description
4. cleans the text
5. vectorizes documents using TF-IDF
6. ranks resumes with cosine similarity
7. returns a structured result object

It also supports two execution styles:
- `run()` for simple ranking output
- `run_detailed()` for full metadata and dashboard use
- `run_from_documents()` for in-memory text, such as uploaded files

### `src/visualization.py`

Creates charts and exportable result files.

Important class:
- `RankingVisualizer`

Capabilities:
- build a horizontal bar chart for rankings
- build a score-trend line chart
- summarize score statistics for dashboard KPI cards
- convert ranking data to CSV bytes
- save plot images and CSV files to disk

This module powers both the CLI artifact generation and the dashboard visualizations.

### `src/__init__.py`

Marks `src` as a Python package so modules can be imported cleanly.

---

## 4) Data and sample assets

### `resumes/`

Contains sample resumes used for local testing and demo runs.

Files found in the workspace:
- `Resume1.pdf`
- `Resume2.pdf`
- `Resume3.pdf`
- `resume4.pdf`
- `Resume 5.pdf`
- `Resume6.pdf`
- `Resume7.pdf`
- `sample.pdf`

### `job_descriptions/job.txt`

A sample job description used by the CLI and local-path dashboard mode.

### `outputs/`

Generated artifacts are stored here.

Current example outputs:
- `ranking_plot.png`
- `ranking_results.csv`

### `data/`

The `data/` folder is present but empty in the current workspace.

---

## 5) How the logic works step by step

### A. Input collection

The project accepts resumes and a job description through either:
- local filesystem paths, or
- uploaded files in the Streamlit interface

### B. File parsing

The parser extracts raw text from PDF and DOCX files.

### C. Text cleaning

The preprocessor removes punctuation, special characters, and common stopwords.

### D. Feature extraction

TF-IDF converts the cleaned text into vectors so machine learning similarity methods can compare documents numerically.

### E. Similarity scoring

Cosine similarity measures how close each resume is to the job description vector.

### F. Ranking

The resumes are sorted from most relevant to least relevant.

### G. Presentation

Results are displayed as:
- ranking table
- summary metrics
- charts
- downloadables
- snippet previews
- keyword highlights

---

## 6) Output artifacts

The project can generate:

- `ranking_plot.png` — visual ranking chart
- `ranking_results.csv` — structured ranking report
- Streamlit dashboard tables and charts
- in-browser PDF previews for uploaded resumes

---

## 7) Strengths of the project

- Clear modular architecture
- Supports both CLI and web UI
- Handles PDF and DOCX resumes
- Produces explainable ranking results
- Includes charts and CSV export
- Good UI polish for a portfolio/demo project
- Supports both local files and uploaded documents

---

## 8) Current limitations

This project is strong for a demo or portfolio, but it is still lightweight compared with a production ATS.

Limitations include:
- no deep semantic matching model
- no named-entity extraction or skill ontology
- no database persistence
- no authentication or multi-user support
- no automated test suite visible in the current workspace
- no production deployment configuration
- ranking is based on lexical similarity, not a full hiring decision model

---

## 9) Project level assessment

### Overall level: **Intermediate to advanced portfolio project**

Why:
- It has a real end-to-end NLP pipeline
- It uses several standard libraries correctly
- It includes both CLI and modern web UI layers
- It has visual reporting and export features
- It is cleanly separated into reusable modules
- It is more than a toy script, but not yet a full enterprise platform

### Best short description

**A polished intermediate Python NLP project with a Streamlit dashboard and TF-IDF-based resume ranking.**

### If you want a recruiter-style label

You could describe it as:
> “A resume screening and ranking application built in Python using TF-IDF, cosine similarity, and Streamlit for interactive analysis.”

---

## 10) Suggested one-line summary

**This project parses resumes, compares them with a job description using TF-IDF and cosine similarity, ranks candidates, and presents the results in a dashboard and exportable reports.**

---

## 11) Suggested improvement ideas

If you want to take the project to the next level, consider adding:

- semantic embeddings with Sentence-BERT or similar models
- skill extraction and keyword grouping
- OCR support for scanned PDFs
- a persistent database for candidates and jobs
- authentication and user roles
- automated tests for parsers, ranking, and UI helpers
- deployment configuration for cloud hosting
- result explanations showing why a resume matched

---

## 12) Final verdict

This is a **well-structured, portfolio-ready NLP application**.
It demonstrates practical text processing, similarity-based ranking, and a polished Streamlit interface.
The project level is best described as **intermediate**, with some **advanced presentation and architecture choices**.

