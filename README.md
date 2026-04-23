# Resume Screening System

Automatically ranks resumes against a job description using TF-IDF + cosine similarity and generates visual reports.

## Features

- Parse PDF and DOCX resumes
- Clean and preprocess text
- Rank resumes by semantic relevance to a job description
- Export ranking plot (`PNG`) and report (`CSV`)
- Interactive Streamlit dashboard for visual analysis
- Resume summary cards and match score breakdown
- PDF upload previews in the web dashboard
- Multiple charts for ranking and score trends
- Sidebar job summary panel and highlighted keywords
- Resume text snippet previews for top matches
- Cleaner modern UI theme

## Project Structure

- `src/` core pipeline modules
- `app/main.py` production-style CLI runner
- `app/web.py` Streamlit web dashboard
- `resumes/` sample resumes
- `job_descriptions/job.txt` sample job description

## Setup

```bash
python -m venv venv
venv\\Scripts\\activate
pip install -r requirements.txt
```

## Run (CLI)

```bash
python -m app.main --resumes resumes --job job_descriptions/job.txt --top-k 8 --save-csv
```

This generates:

- `outputs/ranking_plot.png`
- `outputs/ranking_results.csv` (when `--save-csv` is provided)

## Run (Web Dashboard)

```bash
streamlit run app/web.py
```

The dashboard supports:

- Local-path mode (existing folders/files)
- Upload mode (PDF/DOCX resumes + job description text)
- Interactive ranked table, chart, and CSV download
- Resume summary cards and visual score breakdowns
- PDF previews directly inside the dashboard
- Sidebar job summary panel with key terms
- Resume snippet previews for the best matches

