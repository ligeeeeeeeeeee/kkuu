from __future__ import annotations

import json
from importlib.resources import files
from pathlib import Path
from typing import Any


class ConfigurationError(ValueError):
    pass


def load_rules(path: str | None = None) -> dict[str, Any]:
    source = Path(path) if path else files("meta_ads_validator").joinpath("default_rules.json")
    try:
        with source.open("r", encoding="utf-8") as handle:
            rules = json.load(handle)
    except (OSError, json.JSONDecodeError) as exc:
        raise ConfigurationError(f"Cannot load rules from {source}: {exc}") from exc

    for key in ("required_fields", "header_aliases", "patterns", "budget"):
        if key not in rules:
            raise ConfigurationError(f"Rules file is missing required key: {key}")
    return rules
