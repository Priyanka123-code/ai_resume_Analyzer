"""Expected application errors that can safely be shown in the UI."""


class ResumeAnalyzerError(Exception):
    """Base error for an expected user-facing failure."""


class PdfExtractionError(ResumeAnalyzerError):
    """Raised when a resume cannot be read as a useful PDF."""


class GeminiServiceError(ResumeAnalyzerError):
    """Raised when Gemini cannot return a valid analysis."""
