"""SQLite persistence and report exports."""

import csv
import json
import sqlite3
from io import StringIO
from pathlib import Path

from src.models.schemas import AnalysisReport


class ReportRepository:
    """Store compact completed reports in a local SQLite database."""

    def __init__(self, database_path: Path) -> None:
        self._database_path = database_path
        self._database_path.parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def initialize(self) -> None:
        with sqlite3.connect(self._database_path) as connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS reports (
                    id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    resume_name TEXT NOT NULL,
                    compatibility_score INTEGER NOT NULL,
                    report_json TEXT NOT NULL
                )"""
            )

    def save(self, report: AnalysisReport) -> None:
        payload = report.model_dump_json()
        with sqlite3.connect(self._database_path) as connection:
            connection.execute(
                "INSERT OR REPLACE INTO reports VALUES (?, ?, ?, ?, ?)",
                (str(report.id), report.created_at.isoformat(), report.resume_name, report.compatibility_score, payload),
            )

    def list_reports(self) -> list[AnalysisReport]:
        with sqlite3.connect(self._database_path) as connection:
            rows = connection.execute(
                "SELECT report_json FROM reports ORDER BY created_at DESC"
            ).fetchall()
        return [AnalysisReport.model_validate_json(row[0]) for row in rows]

    @staticmethod
    def as_json(report: AnalysisReport) -> str:
        return json.dumps(report.model_dump(mode="json"), indent=2)

    @staticmethod
    def as_csv(report: AnalysisReport) -> str:
        output = StringIO()
        writer = csv.DictWriter(output, fieldnames=["field", "value"])
        writer.writeheader()
        for field, value in report.model_dump(mode="json").items():
            writer.writerow({"field": field, "value": json.dumps(value) if isinstance(value, (list, dict)) else value})
        return output.getvalue()
