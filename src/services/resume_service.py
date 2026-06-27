"""Orchestration service for a complete resume analysis."""

from src.models.schemas import AnalysisReport, AnalysisRequest
from src.services.llm_service import GeminiService
from src.services.report_service import ReportRepository


class ResumeAnalyzer:
    """Analyze, persist, and return a validated resume report."""

    def __init__(self, gemini: GeminiService, repository: ReportRepository) -> None:
        self._gemini = gemini
        self._repository = repository

    def analyze(self, request: AnalysisRequest) -> AnalysisReport:
        report = self._gemini.analyze(request)
        self._repository.save(report)
        return report
