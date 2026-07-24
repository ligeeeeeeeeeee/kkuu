from __future__ import annotations

import re
from datetime import date, datetime
from typing import Any

from .models import Issue, ValidationResult


def _normalize_header(value: str) -> str:
    return re.sub(r"[\s/_-]+", " ", value.strip().lower())


def _map_headers(row: dict[str, Any], aliases: dict[str, list[str]]) -> dict[str, Any]:
    source = {_normalize_header(key): value for key, value in row.items()}
    mapped = {}
    for field, choices in aliases.items():
        for choice in choices:
            normalized = _normalize_header(choice)
            if normalized in source:
                mapped[field] = source[normalized]
                break
    return mapped


def _text(value: Any) -> str:
    return str(value).strip() if value is not None else ""


def _date_token(value: Any) -> str | None:
    if isinstance(value, (date, datetime)):
        return value.strftime("%Y%m%d")
    raw = _text(value)
    for pattern in ("%Y-%m-%d", "%Y/%m/%d", "%Y%m%d"):
        try:
            return datetime.strptime(raw, pattern).strftime("%Y%m%d")
        except ValueError:
            continue
    return None


def validate(rows: list[dict[str, Any]], rules: dict[str, Any], source: str = "") -> ValidationResult:
    issues: list[Issue] = []
    aliases = rules["header_aliases"]
    patterns = {key: re.compile(value) for key, value in rules["patterns"].items()}
    seen_ads: dict[str, int] = {}
    seen_creatives: dict[str, int] = {}

    for index, original in enumerate(rows, start=2):
        row = _map_headers(original, aliases)

        for field in rules["required_fields"]:
            if not _text(row.get(field)):
                issues.append(Issue(index, field, "required", "error", "Required value is missing."))

        matches: dict[str, re.Match[str]] = {}
        for field, pattern in patterns.items():
            value = _text(row.get(field))
            if value:
                match = pattern.fullmatch(value)
                if match:
                    matches[field] = match
                else:
                    issues.append(
                        Issue(index, field, "invalid_name", "error", "Name does not match the configured pattern.", value)
                    )

        country = _text(row.get("country")).upper()
        if country and not re.fullmatch(rules.get("country_pattern", r"^[A-Z]{2}$"), country):
            issues.append(Issue(index, "country", "invalid_country", "error", "Use a two-letter country code.", country))

        objective = _text(row.get("objective")).upper()
        allowed = rules.get("allowed_objectives", [])
        if objective and allowed and objective not in allowed:
            issues.append(
                Issue(index, "objective", "unknown_objective", "warning", "Objective is not in the configured list.", objective)
            )

        budget_raw = _text(row.get("daily_budget"))
        if budget_raw:
            try:
                budget = float(budget_raw)
                minimum = float(rules["budget"]["minimum"])
                maximum = float(rules["budget"]["maximum"])
                if not minimum <= budget <= maximum:
                    issues.append(
                        Issue(index, "daily_budget", "budget_range", "error", f"Budget must be between {minimum:g} and {maximum:g}.", budget_raw)
                    )
            except ValueError:
                issues.append(Issue(index, "daily_budget", "invalid_budget", "error", "Budget must be numeric.", budget_raw))

        start_token = _date_token(row.get("start_date"))
        if _text(row.get("start_date")) and not start_token:
            issues.append(
                Issue(index, "start_date", "invalid_date", "error", "Use YYYY-MM-DD, YYYY/MM/DD, or YYYYMMDD.", row.get("start_date"))
            )

        reference = matches.get("campaign_name")
        if reference:
            expected = reference.groupdict()
            for field in ("adset_name", "ad_name"):
                match = matches.get(field)
                if not match:
                    continue
                actual = match.groupdict()
                for token in ("product", "country", "event", "date"):
                    if token in expected and token in actual and expected[token] != actual[token]:
                        issues.append(
                            Issue(index, field, f"{token}_mismatch", "error", f"{token} differs from Campaign.", actual[token])
                        )
            if country and expected.get("country") != country:
                issues.append(
                    Issue(index, "country", "country_mismatch", "error", "Country differs from Campaign name.", country)
                )
            if start_token and expected.get("date") != start_token:
                issues.append(
                    Issue(index, "start_date", "date_mismatch", "error", "Start date differs from Campaign name.", start_token)
                )

        ad_name = _text(row.get("ad_name"))
        if ad_name:
            if ad_name in seen_ads:
                issues.append(
                    Issue(index, "ad_name", "duplicate_ad", "error", f"Duplicate ad name; first seen on row {seen_ads[ad_name]}.", ad_name)
                )
            else:
                seen_ads[ad_name] = index

        creative = _text(row.get("creative_id"))
        if creative:
            if creative in seen_creatives:
                severity = rules.get("duplicate_creative_severity", "warning")
                issues.append(
                    Issue(index, "creative_id", "duplicate_creative", severity, f"Creative is reused; first seen on row {seen_creatives[creative]}.", creative)
                )
            else:
                seen_creatives[creative] = index

    return ValidationResult(source, len(rows), tuple(issues))
