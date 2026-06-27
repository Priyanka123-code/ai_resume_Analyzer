"""Streamlit entry point for AI Resume Analyzer."""

import logging

import pandas as pd
import streamlit as st
from pydantic import ValidationError

from src.config import get_settings
from src.models.schemas import AnalysisReport, AnalysisRequest
from src.services.llm_service import GeminiService
from src.services.pdf_service import PdfService
from src.services.report_service import ReportRepository
from src.services.resume_service import ResumeAnalyzer
from src.utils.exceptions import ResumeAnalyzerError
from src.utils.logger import configure_logging


@st.cache_resource
def build_analyzer() -> tuple[ResumeAnalyzer, ReportRepository]:
    """Build reusable services once per Streamlit process."""
    settings = get_settings()
    logger = configure_logging(settings.log_level)
    repository = ReportRepository(settings.database_path)
    return ResumeAnalyzer(GeminiService(settings, logger), repository), repository


def show_report(report: AnalysisReport, repository: ReportRepository) -> None:
    """Render one validated report and its two export formats."""
    st.subheader(f"Compatibility score: {report.compatibility_score}/100")
    st.progress(report.compatibility_score)
    st.write(report.summary)
    left, right = st.columns(2)
    left.write("**Matched skills**")
    left.write(report.matched_skills or ["No direct skill matches identified."])
    right.write("**Missing skills**")
    right.write(report.missing_skills or ["No missing skills identified."])
    st.write("**Strengths**")
    st.write(report.strengths)
    st.write("**Improvements**")
    st.dataframe(pd.DataFrame([item.model_dump() for item in report.improvements]), hide_index=True)
    st.write("**ATS recommendations**")
    st.write(report.ats_recommendations)
    st.download_button("Download JSON report", repository.as_json(report), "resume_report.json", "application/json")
    st.download_button("Download CSV report", repository.as_csv(report), "resume_report.csv", "text/csv")


def main() -> None:
    st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="wide")
    st.title("AI Resume Analyzer")
    st.caption("Upload a text-based resume PDF, add a job description, and receive Gemini-powered ATS feedback.")
    try:
        analyzer, repository = build_analyzer()
    except ValidationError:
        st.error("Configuration is missing. Copy .env.example to .env and add GEMINI_API_KEY.")
        return

    uploaded_file = st.file_uploader("Resume PDF", type=["pdf"])
    job_description = st.text_area("Job description", height=220, placeholder="Paste the full job description here.")
    if st.button("Analyze resume", type="primary"):
        if uploaded_file is None or not job_description.strip():
            st.warning("Please upload a PDF and paste a job description.")
        else:
            try:
                resume_text = PdfService.extract_text(uploaded_file.getvalue())
                request = AnalysisRequest(
                    resume_text=resume_text,
                    job_description=job_description,
                    resume_name=uploaded_file.name,
                )
                with st.spinner("Gemini is reviewing the resume..."):
                    report = analyzer.analyze(request)
                st.session_state["report"] = report
            except (ResumeAnalyzerError, ValidationError) as exc:
                logging.getLogger("resume_analyzer").info("analysis_rejected error=%s", type(exc).__name__)
                st.error(str(exc))

    report = st.session_state.get("report")
    if report:
        show_report(report, repository)

    with st.expander("Saved reports"):
        reports = repository.list_reports()
        if reports:
            st.dataframe(pd.DataFrame([{
                "resume": item.resume_name,
                "score": item.compatibility_score,
                "created": item.created_at.strftime("%Y-%m-%d %H:%M"),
            } for item in reports]), hide_index=True)
        else:
            st.caption("Completed reports will appear here.")


if __name__ == "__main__":
    main()
