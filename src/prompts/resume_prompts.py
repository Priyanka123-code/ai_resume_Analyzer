"""Centralized, versionable instructions for Gemini resume analysis.

Purpose: compare a resume with one job description without inventing evidence.
Input schema: `AnalysisRequest` in `src.models.schemas`.
Output schema: `AnalysisReport` in `src.models.schemas`.
Example usage: `build_analysis_prompt(resume_text, job_description)`.
"""

import json

from src.models.schemas import AnalysisReport


SYSTEM_INSTRUCTION = """You are an expert ATS resume reviewer. Be fair, specific,
and evidence-based. Never claim a skill is present unless it appears in the
resume. Return only JSON matching the requested schema. Use lowercase `high`,
`medium`, or `low` for improvement priority."""


def build_analysis_prompt(resume_text: str, job_description: str) -> str:
    """Build a clear prompt with the report's JSON schema embedded."""
    schema = json.dumps(AnalysisReport.model_json_schema(), indent=2)
    return f"""Purpose: assess how well this resume fits the job description.

Input schema:
- resume_text: string
- job_description: string

Output schema:
{schema}

Resume:
---
{resume_text}
---

Job description:
---
{job_description}
---

Return a concise, actionable report. The compatibility score is 0 to 100."""
