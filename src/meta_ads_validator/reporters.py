from __future__ import annotations

import json

from .models import ValidationResult


def render_text(result: ValidationResult) -> str:
    status = "PASS" if result.passed else "FAIL"
    lines = [
        f"{status}  {result.source}",
        f"Rows: {result.rows_checked} | Errors: {result.errors} | Warnings: {result.warnings}",
    ]
    for issue in result.issues:
        lines.append(
            f"[{issue.severity.upper()}] row {issue.row} · {issue.field} · {issue.code}: {issue.message}"
        )
    return "\n".join(lines) + "\n"


def render_json(result: ValidationResult) -> str:
    return json.dumps(result.as_dict(), ensure_ascii=False, indent=2) + "\n"


def _escape(value: object) -> str:
    return str(value if value is not None else "").replace("|", "\\|").replace("\n", " ")


def render_markdown(result: ValidationResult) -> str:
    status = "✅ Passed" if result.passed else "❌ Failed"
    lines = [
        "# Meta Ads Plan Validation Report",
        "",
        f"- **Source:** `{result.source}`",
        f"- **Status:** {status}",
        f"- **Rows checked:** {result.rows_checked}",
        f"- **Errors:** {result.errors}",
        f"- **Warnings:** {result.warnings}",
        "",
    ]
    if not result.issues:
        lines.append("No issues found.")
    else:
        lines.extend(
            [
                "| Severity | Row | Field | Code | Message | Value |",
                "| --- | ---: | --- | --- | --- | --- |",
            ]
        )
        for issue in result.issues:
            lines.append(
                f"| {_escape(issue.severity)} | {issue.row} | {_escape(issue.field)} | "
                f"{_escape(issue.code)} | {_escape(issue.message)} | {_escape(issue.value)} |"
            )
    return "\n".join(lines) + "\n"


def render(result: ValidationResult, output_format: str) -> str:
    if output_format == "json":
        return render_json(result)
    if output_format == "markdown":
        return render_markdown(result)
    return render_text(result)
