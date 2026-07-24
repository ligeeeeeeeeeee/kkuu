from __future__ import annotations

import csv
from pathlib import Path
from typing import Any, Iterable


class InputError(ValueError):
    pass


def _clean_rows(headers: Iterable[Any], rows: Iterable[Iterable[Any]]) -> list[dict[str, Any]]:
    cleaned_headers = [str(value or "").strip() for value in headers]
    if not any(cleaned_headers):
        raise InputError("The input file has no header row.")
    result = []
    for values in rows:
        row = {header: value for header, value in zip(cleaned_headers, values) if header}
        if any(value not in (None, "") for value in row.values()):
            result.append(row)
    return result


def read_csv(path: Path) -> list[dict[str, Any]]:
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle)
            headers = next(reader, None)
            if headers is None:
                raise InputError("The CSV file is empty.")
            return _clean_rows(headers, reader)
    except UnicodeDecodeError as exc:
        raise InputError("CSV must use UTF-8 encoding.") from exc


def read_xlsx(path: Path, sheet: str | None = None) -> list[dict[str, Any]]:
    try:
        from openpyxl import load_workbook
    except ImportError as exc:
        raise InputError(
            'Excel support requires openpyxl. Install with: pip install "meta-ads-plan-validator[excel]"'
        ) from exc

    try:
        workbook = load_workbook(path, read_only=True, data_only=True)
    except Exception as exc:
        raise InputError(f"Cannot open Excel file: {exc}") from exc

    if sheet and sheet not in workbook.sheetnames:
        raise InputError(f"Sheet '{sheet}' not found. Available: {', '.join(workbook.sheetnames)}")
    worksheet = workbook[sheet] if sheet else workbook.active
    rows = worksheet.iter_rows(values_only=True)
    headers = next(rows, None)
    if headers is None:
        raise InputError("The Excel sheet is empty.")
    return _clean_rows(headers, rows)


def read_plan(path_value: str, sheet: str | None = None) -> list[dict[str, Any]]:
    path = Path(path_value)
    if not path.is_file():
        raise InputError(f"Input file not found: {path}")
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return read_csv(path)
    if suffix == ".xlsx":
        return read_xlsx(path, sheet)
    raise InputError("Supported input formats are .csv and .xlsx.")
