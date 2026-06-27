# Architecture

## Goal

AI Resume Analyzer compares text extracted from a PDF resume with a pasted job
description. It returns a structured, explainable report and stores completed
reports locally so they can be exported later.

## Design choices

- One Streamlit service: the UI and application code run in one Python process.
- Small modules: each service has one job and can be tested independently.
- SQLite is used only for saved reports. Resume PDFs are processed in memory and
  are not stored.
- Gemini is called only after local PDF validation and text extraction succeed.

```mermaid
flowchart TD
    U[User] --> UI[Streamlit UI]
    UI --> PDF[PDF Service]
    PDF --> RS[Resume Service]
    UI --> RS
    RS --> PE[Prompt Engine]
    PE --> G[Gemini API]
    G --> RS
    RS --> DB[(SQLite reports)]
    RS --> UI
    UI --> EX[CSV and JSON export]
```

## Folder structure

```text
ai_resume_analyzer/
  app.py                    # Streamlit entry point
  src/
    config.py               # settings from .env
    models/schemas.py       # Pydantic input/output models
    prompts/                # centralized Gemini instructions
    services/               # PDF, Gemini, resume, report services
    utils/                  # exceptions and logging
  tests/                    # unit, integration, startup tests
```

## Internal contracts

| Component | Input | Output |
| --- | --- | --- |
| `PdfService.extract_text` | PDF bytes | non-empty resume text |
| `ResumeAnalyzer.analyze` | resume text + job description | validated `AnalysisReport` |
| `ReportRepository.save` | `AnalysisReport` | stored report id |
| `ReportRepository.list_reports` | none | report summaries |

Gemini is instructed to return only JSON that matches `AnalysisReport`. The
application validates that JSON with Pydantic before displaying or saving it.

## Acceptance criteria

- Python 3.12 runs the application and test suite.
- A valid PDF and job description produce a report when a valid Gemini key is set.
- Invalid PDFs, empty text, invalid keys, API failures, rate limits, and malformed
  model responses show clear user-facing errors.
- Reports persist in SQLite and export as JSON or CSV.
- No secret is committed; `.env` is ignored and `.env.example` is safe to copy.

## Risks and mitigations

| Risk | Mitigation |
| --- | --- |
| Scanned PDF has no text layer | explain that an OCR-capable PDF is required |
| Gemini availability or quota failure | catch SDK failures and ask the user to retry |
| Model produces bad JSON | request JSON schema output and validate it with Pydantic |
| Sensitive resume data | process upload in memory; only save report text locally |

## Phase 1 self-review

The design is intentionally a single service with a direct request path. It
does not introduce an API server, queue, authentication system, or cloud
database because none is needed for the stated feature set. The boundaries are
enough for a fresher to explain: extract text, ask Gemini, validate the report,
save it, and display/export it.
