"""Gemini adapter using the official `google-genai` SDK."""

import json
import logging

from google import genai
from google.genai import types
from pydantic import ValidationError

from src.config import Settings
from src.models.schemas import AnalysisReport, AnalysisRequest
from src.prompts.resume_prompts import SYSTEM_INSTRUCTION, build_analysis_prompt
from src.utils.exceptions import GeminiServiceError


class GeminiService:
    """Request one schema-constrained resume analysis from Gemini."""

    def __init__(self, settings: Settings, logger: logging.Logger) -> None:
        self._client = genai.Client(api_key=settings.gemini_api_key)
        self._model = settings.gemini_model
        self._logger = logger

    def analyze(self, request: AnalysisRequest) -> AnalysisReport:
        """Call Gemini and turn its JSON response into a validated report."""
        try:
            response = self._client.models.generate_content(
                model=self._model,
                contents=build_analysis_prompt(request.resume_text, request.job_description),
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    temperature=0.2,
                    response_mime_type="application/json",
                    response_schema=AnalysisReport,
                ),
            )
        except Exception as exc:
            self._logger.warning("gemini_request_failed error=%s", type(exc).__name__)
            raise GeminiServiceError(
                "Gemini could not complete the analysis. Check your API key, quota, and connection, then retry."
            ) from exc
        if not response.text:
            raise GeminiServiceError("Gemini returned an empty response. Please retry.")
        try:
            report = AnalysisReport.model_validate(json.loads(response.text))
        except (json.JSONDecodeError, ValidationError) as exc:
            self._logger.warning("gemini_invalid_response error=%s", type(exc).__name__)
            raise GeminiServiceError("Gemini returned an invalid report. Please retry.") from exc
        return report.model_copy(update={"resume_name": request.resume_name})
