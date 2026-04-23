
from __future__ import annotations

import base64
import html
import re
import sys
import tempfile
from collections import Counter
from pathlib import Path

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import DEFAULT_JOB_DESCRIPTION_PATH, DEFAULT_RESUME_FOLDER, SUPPORTED_RESUME_FORMATS
from src.model import ResumeScreeningSystem, ScreeningResult
from src.visualization import RankingVisualizer


def _inject_theme() -> None:
    """Apply a cleaner, modern visual style to the dashboard."""
    st.markdown(
        """
        <style>
            @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=DM+Mono:wght@400;500&display=swap');

            :root {
                --app-bg: #f0f4fb;
                --surface-bg: #ffffff;
                --surface-border: rgba(15, 23, 42, 0.10);
                --text-strong: #0f172a;
                --text-muted: #475569;
                --brand: #1d5fa8;
                --brand-light: #e8f4ff;
                --brand-accent: #0b5cab;
            }

            html, body, .stApp, .stApp * {
                font-family: 'DM Sans', sans-serif !important;
            }

            .stApp {
                background: var(--app-bg);
                color: var(--text-strong) !important;
            }

            .stApp p, .stApp label,
            .stApp h1, .stApp h2, .stApp h3, .stApp h4 {
                color: var(--text-strong) !important;
            }

            /* Hide Streamlit's default header completely */
            header[data-testid="stHeader"] {
                display: none !important;
            }
            

            /* Remove the default title that Streamlit adds */
            .stApp [data-testid="stMarkdownContainer"] h1 {
                display: none !important;
            }

            /* Remove the default app title block */
            .stApp > div:first-child > div:first-child > div:first-child > div:first-child {
                padding-top: 0 !important;
            }

            /* Remove any default top margin */
            .main .block-container {
                padding-top: 0rem !important;
            }

            /* Sidebar styling */
            section[data-testid="stSidebar"] {
                background: linear-gradient(180deg, #f7fbff 0%, #eff6ff 100%);
                border-right: 1px solid rgba(17, 24, 39, 0.08);
            }

            /* Input fields */
            [data-testid="stTextInput"] input,
            [data-testid="stTextArea"] textarea,
            [data-testid="stNumberInput"] input,
            [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
            [data-testid="stDataFrame"] {
                background: var(--surface-bg) !important;
                color: var(--text-strong) !important;
                border-color: var(--surface-border) !important;
                border-radius: 8px !important;
            }

            /* Cards */
            .dashboard-card {
                background: var(--surface-bg);
                border: 1px solid var(--surface-border);
                border-radius: 16px;
                padding: 1rem 1rem 0.85rem 1rem;
                box-shadow: 0 8px 24px rgba(15, 23, 42, 0.05);
                transition: transform 0.2s ease, box-shadow 0.2s ease;
            }

            .dashboard-card:hover {
                transform: translateY(-2px);
                box-shadow: 0 12px 28px rgba(15, 23, 42, 0.1);
            }

            .summary-card {
                background: linear-gradient(180deg, #ffffff 0%, #f7fbff 100%);
                border: 1px solid rgba(44,127,184,0.12);
                border-radius: 16px;
                padding: 1rem;
                min-height: 130px;
                transition: transform 0.2s ease;
            }

            .summary-card:hover {
                transform: translateY(-2px);
            }

            .resume-card {
                background: linear-gradient(180deg, rgba(255,255,255,0.96), rgba(248,251,255,0.98));
                border: 1px solid rgba(17,24,39,0.10);
                border-radius: 16px;
                padding: 1rem 1rem 0.9rem 1rem;
                box-shadow: 0 10px 24px rgba(15, 23, 42, 0.05);
                min-height: 240px;
                transition: all 0.2s ease;
            }

            .resume-card:hover {
                transform: translateY(-3px);
                box-shadow: 0 16px 32px rgba(15, 23, 42, 0.12);
            }

            /* Keyword chips */
            .keyword-chip {
                display: inline-block;
                background: #e8f4ff;
                color: #0b5cab;
                border: 1px solid #b6dbf6;
                border-radius: 999px;
                padding: 0.22rem 0.55rem;
                margin: 0 0.22rem 0.22rem 0;
                font-size: 0.78rem;
                font-weight: 600;
                line-height: 1.2;
                transition: all 0.2s ease;
            }

            .keyword-chip:hover {
                background: #d4e8fc;
                transform: scale(1.02);
            }

            .keyword-chip-dark {
                background: #dceefc;
                border-color: #afd4f6;
                color: #174a7a;
            }

            .snippet-box {
                color: #334155;
                font-size: 0.90rem;
                line-height: 1.55;
                margin-top: 0.55rem;
                padding: 0.5rem;
                background: #f8fafc;
                border-radius: 8px;
            }

            mark.keyword-highlight {
                background: #fef3c7;
                color: #7c2d12;
                padding: 0.02rem 0.18rem;
                border-radius: 4px;
            }

            .muted-text {
                color: var(--text-muted);
                font-size: 0.88rem;
            }

            /* Metrics */
            [data-testid="stMetricValue"], 
            [data-testid="stMetricLabel"] {
                color: var(--text-strong) !important;
            }

            /* =====================================================
               PRIMARY ACTION BUTTONS — .stButton only
               Deliberately scoped away from file uploader buttons.
            ===================================================== */
            .stButton > button {
                background: linear-gradient(90deg, #1d5fa8 0%, #2c7be5 100%) !important;
                color: #ffffff !important;
                border: none !important;
                border-radius: 10px !important;
                font-weight: 600 !important;
                transition: all 0.2s ease !important;
            }

            .stButton > button:hover {
                background: linear-gradient(90deg, #174f93 0%, #2368cc 100%) !important;
                transform: translateY(-1px);
                box-shadow: 0 4px 12px rgba(29, 95, 168, 0.3) !important;
                color: #ffffff !important;
            }

            .stButton > button:active {
                transform: translateY(0px);
            }

            /* Keep button label text white */
            .stButton > button p,
            .stButton > button span {
                color: #ffffff !important;
            }

            /* Download button — green */
            [data-testid="stDownloadButton"] > button {
                background: linear-gradient(90deg, #059669 0%, #10b981 100%) !important;
                color: #ffffff !important;
                border: none !important;
                border-radius: 10px !important;
                font-weight: 600 !important;
            }

            [data-testid="stDownloadButton"] > button:hover {
                background: linear-gradient(90deg, #047857 0%, #059669 100%) !important;
                transform: translateY(-1px);
                box-shadow: 0 4px 12px rgba(5, 150, 105, 0.3) !important;
                color: #ffffff !important;
            }

            [data-testid="stDownloadButton"] > button p,
            [data-testid="stDownloadButton"] > button span {
                color: #ffffff !important;
            }

            /* =====================================================
               FILE UPLOADER — restore visibility
               The global `.stApp *` font rule + the .stButton gradient
               were both leaking into the uploader's internal <button>.
               We explicitly undo both here.
            ===================================================== */
            
            [data-testid="stFileUploader"] li * {
            color: #000000 !important;
            }
            /* Dropzone outer box */
            [data-testid="stFileUploaderDropzone"] {
                background: #ffffff !important;
                border: 2px dashed #93c5fd !important;
                border-radius: 12px !important;
                padding: 1rem !important;
            }

            /* "Browse files" button — white bg with blue border/text */
            [data-testid="stFileUploaderDropzone"] button,
            [data-testid="stFileUploader"] section button {
                background: #ffffff !important;
                background-image: none !important;   /* cancels any inherited gradient */
                color: #1d5fa8 !important;
                border: 1.5px solid #1d5fa8 !important;
                border-radius: 8px !important;
                font-weight: 600 !important;
                padding: 0.35rem 1rem !important;
                font-size: 0.88rem !important;
                box-shadow: none !important;
                transition: background 0.18s ease, color 0.18s ease !important;
            }

            [data-testid="stFileUploaderDropzone"] button:hover,
            [data-testid="stFileUploader"] section button:hover {
                background: #e8f4ff !important;
                background-image: none !important;
                color: #0b5cab !important;
                border-color: #0b5cab !important;
                transform: none !important;           /* no lift on file buttons */
                box-shadow: none !important;
            }

            /* Inner text/span of browse button */
            [data-testid="stFileUploaderDropzone"] button span,
            [data-testid="stFileUploaderDropzone"] button p,
            [data-testid="stFileUploader"] section button span,
            [data-testid="stFileUploader"] section button p {
                color: #1d5fa8 !important;
            }

            /* Drag-and-drop hint text below the button */
            [data-testid="stFileUploaderDropzoneInstructions"] span,
            [data-testid="stFileUploaderDropzoneInstructions"] small {
                color: #475569 !important;
            }

            /* Dataframe styling */
            .dataframe {
                border-radius: 8px;
                overflow: hidden;
            }

            /* Success/Error/Warning messages */
            .stAlert {
                border-radius: 8px;
                border-left-width: 4px;
            }

            /* Expander styling */
            .streamlit-expanderHeader {
                background: transparent;
                border-radius: 8px;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )



def _render_top_header() -> None:
    """Render a polished, professional page header banner."""
    # Use st.markdown with proper HTML
    st.markdown(
        f"""
        <div style="
            background: linear-gradient(135deg, #0f2d5c 0%, #1d5fa8 60%, #2c7be5 100%);
            border-radius: 18px;
            padding: 1.2rem 2rem;
            margin-bottom: 2rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
            box-shadow: 0 8px 32px rgba(15, 45, 92, 0.22);
        ">
            <div style="display: flex; align-items: center; gap: 1rem;">
                <div style="
                    background: rgba(255,255,255,0.15);
                    border-radius: 14px;
                    width: 52px;
                    height: 52px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-size: 1.7rem;
                ">📋</div>
                <div>
                    <div style="
                        font-size: 1.55rem;
                        font-weight: 800;
                        color: #ffffff;
                        letter-spacing: -0.3px;
                        line-height: 1.2;
                    ">Resume Screening Dashboard</div>
                    <div style="
                        font-size: 0.92rem;
                        color: rgba(255,255,255,0.85);
                        margin-top: 0.3rem;
                    ">Rank candidates against a job description and explore results visually</div>
                </div>
            </div>
            <div style="
                background: rgba(255,255,255,0.12);
                border: 1px solid rgba(255,255,255,0.25);
                border-radius: 10px;
                padding: 0.4rem 0.9rem;
                font-size: 0.80rem;
                color: #ffffff;
                font-weight: 600;
                white-space: nowrap;
            ">AI-Powered Screening</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _tokenize_keywords(text: str) -> list[str]:
    """Tokenize text into keywords."""
    tokens = re.findall(r"[A-Za-z][A-Za-z0-9+#.-]{1,}", text.lower())
    from src.config import STOPWORDS
    return [token for token in tokens if token not in STOPWORDS and len(token) > 2]


@st.cache_data(ttl=3600)
def _extract_keywords(text: str, limit: int = 8) -> list[str]:
    """Extract top keywords from text with caching."""
    if not text:
        return []
    counts = Counter(_tokenize_keywords(text))
    return [word for word, _ in counts.most_common(limit)]


def _safe_html_text(text: str, max_len: int = 90) -> str:
    """Escape and trim text used inside custom HTML blocks."""
    compact = " ".join((text or "").split())
    if len(compact) > max_len:
        compact = compact[: max_len - 3] + "..."
    return html.escape(compact)


def _highlight_text(text: str, keywords: list[str]) -> str:
    """Highlight keywords in text with HTML mark tags."""
    if not text:
        return ""
    safe_text = html.escape(text)
    filtered = [keyword.strip() for keyword in keywords if keyword and keyword.strip()]
    if not filtered:
        return safe_text
    pattern = re.compile(
        r"\b(" + "|".join(re.escape(kw) for kw in sorted(set(filtered), key=len, reverse=True)) + r")\b",
        re.IGNORECASE,
    )
    return pattern.sub(lambda m: f'<mark class="keyword-highlight">{m.group(0)}</mark>', safe_text)


def _extract_snippet(text: str, keywords: list[str], width: int = 220) -> str:
    """Extract a text snippet around keyword occurrences."""
    if not text:
        return "No resume text available for preview."
    lowered = text.lower()
    positions = [lowered.find(kw.lower()) for kw in keywords if kw and kw.lower() in lowered]
    start = max(min(positions) - 90, 0) if positions else 0
    snippet = text[start : start + width].strip()
    if start > 0:
        snippet = "…" + snippet
    if start + width < len(text):
        snippet = snippet + "…"
    return snippet


def _render_keyword_chips(keywords: list[str], dark: bool = False) -> None:
    """Render keyword chips as HTML."""
    if not keywords:
        st.caption("No strong keyword matches found.")
        return
    chip_class = "keyword-chip keyword-chip-dark" if dark else "keyword-chip"
    chips = "".join(f'<span class="{chip_class}">{html.escape(kw)}</span>' for kw in keywords)
    st.markdown(f"<div>{chips}</div>", unsafe_allow_html=True)


def _render_ranked_table(result: ScreeningResult, top_k: int) -> pd.DataFrame:
    """Create a ranked DataFrame from screening results."""
    top_k = max(int(top_k), 1)
    job_keywords = _extract_keywords(result.job_text, limit=8)

    # Pre-tokenize resume texts for better performance
    resume_tokens = [
        set(_tokenize_keywords(text)) if text else set()
        for text in result.resume_texts
    ]

    labels, values = RankingVisualizer.prepare_ranked_data(
        resume_filenames=result.resume_filenames,
        ranked_indices=result.ranked_indices,
        scores=result.scores,
        top_k=top_k,
    )
    ranked_indices = result.ranked_indices[:top_k]

    rows = []
    for rank, (idx, name, score) in enumerate(zip(ranked_indices, labels, values), start=1):
        # Safely get resume text with bounds checking
        resume_text = result.resume_texts[idx] if idx < len(result.resume_texts) else ""

        # Get matched keywords using pre-tokenized data
        matched_keywords = [
            kw for kw in job_keywords
            if idx < len(resume_tokens) and kw in resume_tokens[idx]
        ]

        rows.append({
            "Rank": rank,
            "Resume": name,
            "Score": float(score),
            "Score %": round(score * 100, 2),
            "Matched Keywords": ", ".join(matched_keywords)[:80],
            "Snippet": _extract_snippet(resume_text, job_keywords, width=120),
        })

    return pd.DataFrame(rows)


def _render_summary_cards(result: ScreeningResult, top_k: int) -> None:
    """Show concise KPI-style summary cards for the ranking results."""
    summary = RankingVisualizer.summarize_scores(result.scores, top_k=top_k)
    labels, values = RankingVisualizer.prepare_ranked_data(
        resume_filenames=result.resume_filenames,
        ranked_indices=result.ranked_indices,
        scores=result.scores,
        top_k=top_k,
    )

    top_name = labels[0] if labels else "N/A"
    top_score = values[0] if values else 0.0
    second_score = values[1] if len(values) > 1 else 0.0
    score_gap = max(top_score - second_score, 0.0)

    cols = st.columns(4)
    cols[0].markdown(
        f"<div class='summary-card'>"
        f"<div class='muted-text'>Candidates Reviewed</div>"
        f"<div style='font-size:1.8rem;font-weight:800;'>{int(summary['candidate_count'])}</div>"
        f"<div class='muted-text'>Total resumes scored</div></div>",
        unsafe_allow_html=True,
    )
    cols[1].markdown(
        f"<div class='summary-card'>"
        f"<div class='muted-text'>Top Match</div>"
        f"<div style='font-size:1.8rem;font-weight:800;color:#0b5cab;'>{summary['top_score'] * 100:.2f}%</div>"
        f"<div class='muted-text'>{html.escape(top_name)}</div></div>",
        unsafe_allow_html=True,
    )
    cols[2].markdown(
        f"<div class='summary-card'>"
        f"<div class='muted-text'>Avg Top Results</div>"
        f"<div style='font-size:1.8rem;font-weight:800;'>{summary['average_top_k'] * 100:.2f}%</div>"
        f"<div class='muted-text'>Across the leading candidates</div></div>",
        unsafe_allow_html=True,
    )
    cols[3].markdown(
        f"<div class='summary-card'>"
        f"<div class='muted-text'>Score Gap</div>"
        f"<div style='font-size:1.8rem;font-weight:800;'>{score_gap * 100:.2f}%</div>"
        f"<div class='muted-text'>Top 1 vs top 2</div></div>",
        unsafe_allow_html=True,
    )


def _render_top_resume_cards(result: ScreeningResult, top_k: int, job_keywords: list[str], max_cards: int = 3) -> None:
    """Render a few visually distinct cards for the best matching resumes."""
    labels, values = RankingVisualizer.prepare_ranked_data(
        resume_filenames=result.resume_filenames,
        ranked_indices=result.ranked_indices,
        scores=result.scores,
        top_k=min(top_k, max_cards),
    )

    if not labels:
        return

    st.subheader("Top Resume Cards")
    cols = st.columns(len(labels))

    for idx, (column, rank_index, name, score) in enumerate(
        zip(cols, result.ranked_indices[: len(labels)], labels, values), start=1
    ):
        # Add bounds checking for resume_texts
        if rank_index >= len(result.resume_texts):
            continue

        resume_text = result.resume_texts[rank_index]
        resume_keywords = _extract_keywords(resume_text, limit=10)
        matched_keywords = [kw for kw in job_keywords if kw in resume_keywords][:6]
        snippet = _extract_snippet(resume_text, matched_keywords or job_keywords, width=240)

        with column:
            safe_name = _safe_html_text(name, max_len=70)
            st.markdown(
                f"""
                <div class="resume-card">
                    <div style="font-size: 0.85rem; color: #6b7280; margin-bottom: 0.25rem;">Rank {idx}</div>
                    <div style="font-size: 1.05rem; font-weight: 700; margin-bottom: 0.5rem;">{safe_name}</div>
                    <div style="font-size: 0.95rem; margin-bottom: 0.35rem;">Match Score</div>
                    <div style="font-size: 1.8rem; font-weight: 800; color: #1f77b4;">{score * 100:.2f}%</div>
                    <div class="muted-text" style="margin-top:0.7rem; margin-bottom:0.35rem;">Top matched keywords</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            _render_keyword_chips(matched_keywords, dark=True)
            st.markdown(
                f"<div class='snippet-box'>{_highlight_text(snippet, matched_keywords or job_keywords)}</div>",
                unsafe_allow_html=True,
            )


def _render_sidebar_job_summary(result: ScreeningResult) -> None:
    """Render a compact job summary panel in the sidebar."""
    job_text = result.job_text or ""
    job_keywords = _extract_keywords(job_text, limit=10)
    word_count = len(re.findall(r"\b\w+\b", job_text))
    resume_count = len(result.resume_filenames)

    with st.sidebar.container():
        st.markdown(
            """
            <div class="dashboard-card">
                <div style="font-size:1rem;font-weight:800;margin-bottom:0.35rem;color:black;">Job Summary</div>
                <div class="muted-text">Extracted from the selected job description</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.caption(f"{word_count} words • {len(job_keywords)} key terms • {resume_count} resumes analyzed")
        _render_keyword_chips(job_keywords, dark=False)
        st.markdown(
            f"<div class='snippet-box'>{_highlight_text(_extract_snippet(job_text, job_keywords, width=260), job_keywords)}</div>",
            unsafe_allow_html=True,
        )


def _render_pdf_preview(uploaded_file) -> None:
    """Embed a PDF preview directly in the dashboard."""
    try:
        file_bytes = uploaded_file.getvalue()

        # Add file size validation (max 10MB)
        if len(file_bytes) > 10 * 1024 * 1024:
            st.warning("PDF file is large (>10MB). Preview might be slow.")

        encoded = base64.b64encode(file_bytes).decode("utf-8")
        iframe_html = f"""
            <iframe
                src="data:application/pdf;base64,{encoded}"
                width="100%"
                height="540px"
                style="border: 1px solid rgba(49, 51, 63, 0.15); border-radius: 12px;"
                title="PDF Preview"
            ></iframe>
        """
        components.html(iframe_html, height=560)
    except Exception as e:
        st.error(f"Could not preview PDF: {str(e)}")


def _render_uploaded_previews(uploaded_resumes) -> None:
    """Show preview controls for uploaded resume files."""
    if not uploaded_resumes:
        return

    st.subheader("Uploaded Resume Preview")
    selected_name = st.selectbox(
        "Choose a resume to preview",
        options=[file.name for file in uploaded_resumes],
    )
    selected_file = next(file for file in uploaded_resumes if file.name == selected_name)

    file_size_kb = len(selected_file.getvalue()) / 1024
    st.caption(f"{selected_file.name} • {file_size_kb:.1f} KB")

    if selected_file.name.lower().endswith(".pdf"):
        _render_pdf_preview(selected_file)
    else:
        st.info("Preview is available for PDF files. DOCX files can still be screened and ranked.")


def _run_local_mode(system: ResumeScreeningSystem, resume_path: str, job_path: str) -> ScreeningResult:
    """Run screening using local file paths."""
    return system.run_detailed(resume_folder=resume_path, job_description_path=job_path)


def _run_upload_mode(
    system: ResumeScreeningSystem,
    uploaded_resumes,
    job_upload,
    job_text_input: str,
) -> ScreeningResult:
    """Run screening using uploaded files."""
    if not uploaded_resumes:
        raise ValueError("Please upload at least one resume file.")

    has_uploaded_job = job_upload is not None
    has_text_job = bool(job_text_input and job_text_input.strip())
    if not has_uploaded_job and not has_text_job:
        raise ValueError("Please upload a job description file or paste job description text.")

    # Create a temporary directory that persists for the operation
    temp_dir = tempfile.mkdtemp(prefix="resume_screening_")
    try:
        temp_root = Path(temp_dir)
        resumes_dir = temp_root / "resumes"
        resumes_dir.mkdir(parents=True, exist_ok=True)

        for uploaded_file in uploaded_resumes:
            suffix = Path(uploaded_file.name).suffix.lower()
            if suffix not in SUPPORTED_RESUME_FORMATS:
                raise ValueError(f"Unsupported resume format for {uploaded_file.name}")
            target_path = resumes_dir / uploaded_file.name
            target_path.write_bytes(uploaded_file.getvalue())

            # Verify file was written
            if not target_path.exists() or target_path.stat().st_size == 0:
                raise IOError(f"Failed to write {uploaded_file.name}")

        job_path = temp_root / "job.txt"
        if has_uploaded_job:
            job_path.write_bytes(job_upload.getvalue())
        else:
            job_path.write_text(job_text_input, encoding="utf-8")

        return system.run_detailed(
            resume_folder=str(resumes_dir),
            job_description_path=str(job_path),
        )
    finally:
        # Clean up temporary directory
        import shutil
        shutil.rmtree(temp_dir, ignore_errors=True)


def main() -> None:
    """Main Streamlit application entry point."""
    st.set_page_config(page_title="Resume Screening System", layout="wide", page_icon="📋")
    _inject_theme()
    _render_top_header()

    with st.sidebar:
        st.header("Run Settings")
        top_k = int(st.number_input("Top K Results", min_value=1, max_value=50, value=10, step=1))
        input_mode = st.radio(
            "Input Mode",
            options=["Local Paths", "Upload Files"],
            index=0,
        )

    system = ResumeScreeningSystem()

    try:
        if input_mode == "Local Paths":
            resume_path = st.text_input("Resume Folder", value=DEFAULT_RESUME_FOLDER)
            job_path = st.text_input("Job Description File", value=DEFAULT_JOB_DESCRIPTION_PATH)
            run_clicked = st.button("Run Screening", type="primary", use_container_width=True)

            if not run_clicked:
                st.info("Configure settings and click 'Run Screening' to start")
                return

            with st.spinner("Running screening analysis..."):
                result = _run_local_mode(system, resume_path=resume_path, job_path=job_path)
        else:
            uploaded_resumes = st.file_uploader(
                "Upload Resume Files (PDF/DOCX)",
                type=["pdf", "docx"],
                accept_multiple_files=True,
            )
            job_upload = st.file_uploader("Upload Job Description (.txt)", type=["txt"])
            job_text_input = st.text_area("Or paste job description", height=180)

            _render_uploaded_previews(uploaded_resumes)

            run_clicked = st.button("Run Screening", type="primary", use_container_width=True)

            if not run_clicked:
                st.info("Upload files and click 'Run Screening' to start")
                return

            if not uploaded_resumes:
                st.error("Please upload at least one resume file.")
                return

            with st.spinner("Processing uploaded files and running screening..."):
                result = _run_upload_mode(
                    system,
                    uploaded_resumes=uploaded_resumes,
                    job_upload=job_upload,
                    job_text_input=job_text_input,
                )
    except Exception as exc:
        st.error(f"Screening failed: {exc}")
        st.exception(exc)  # Show detailed error in development
        return

    # Display results
    table = _render_ranked_table(result, top_k=top_k)
    if table.empty:
        st.warning("No ranking results to display.")
        return

    _render_sidebar_job_summary(result)

    st.subheader("Match Score Breakdown")
    _render_summary_cards(result, top_k=top_k)

    st.subheader("Ranked Resumes")
    st.dataframe(table, use_container_width=True)

    job_keywords = _extract_keywords(result.job_text, limit=10)
    _render_top_resume_cards(result, top_k=top_k, job_keywords=job_keywords)

    # Generate and display charts
    fig = RankingVisualizer.build_ranking_figure(
        resume_filenames=result.resume_filenames,
        ranked_indices=result.ranked_indices,
        scores=result.scores,
        top_k=top_k,
    )

    if fig is not None:
        # Check if the method exists before calling
        if hasattr(RankingVisualizer, 'build_score_trend_figure'):
            trend_fig = RankingVisualizer.build_score_trend_figure(
                resume_filenames=result.resume_filenames,
                ranked_indices=result.ranked_indices,
                scores=result.scores,
                top_k=top_k,
            )
        else:
            trend_fig = None
            st.info("Score trend visualization not available (method not implemented)")

        chart_col, trend_col = st.columns([1.35, 1])
        with chart_col:
            st.subheader("Ranking Chart")
            st.pyplot(fig, clear_figure=True)
        with trend_col:
            st.subheader("Score Trend")
            if trend_fig is not None:
                st.pyplot(trend_fig, clear_figure=True)
            else:
                st.info("Score trend chart unavailable")

    # Download button for CSV results
    csv_bytes = RankingVisualizer.ranking_csv_bytes(
        resume_filenames=result.resume_filenames,
        ranked_indices=result.ranked_indices,
        scores=result.scores,
        top_k=top_k,
    )
    if csv_bytes:
        st.download_button(
            label="📥 Download Ranking CSV",
            data=csv_bytes,
            file_name="ranking_results.csv",
            mime="text/csv",
            use_container_width=True,
        )


if __name__ == "__main__":
    main()