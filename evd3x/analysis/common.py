"""Shared helpers for EVd3x analysis modules."""
from __future__ import annotations

from collections.abc import Iterable

import pandas as pd


def benjamini_hochberg(p_values: Iterable[float]) -> list[float]:
    """Return Benjamini Hochberg adjusted q values in original order."""
    values = [float(p) for p in p_values]
    ranked = sorted(enumerate(values), key=lambda item: item[1])
    q_values = [1.0] * len(values)
    running_min = 1.0
    for rank, (idx, p_value) in reversed(list(enumerate(ranked, start=1))):
        running_min = min(running_min, p_value * len(values) / rank)
        q_values[idx] = min(running_min, 1.0)
    return q_values


def clean_set(values: Iterable[object]) -> set[str]:
    """Return a set of non-empty string values."""
    return {str(value) for value in values if pd.notna(value) and str(value).strip()}


def joined_unique(values: pd.Series | None) -> str:
    """Join unique non-empty values with semicolons for exportable summaries."""
    if values is None:
        return ""
    return ";".join(sorted(clean_set(values)))


def first_nonempty(values: pd.Series | None, fallback: str = "") -> str:
    """Return the first non-empty value from a Series."""
    if values is None:
        return fallback
    for value in values.dropna().astype(str):
        if value.strip():
            return value
    return fallback


def source_count(values: object) -> int:
    """Count semicolon/comma/pipe separated source labels."""
    if pd.isna(values):
        return 0
    text = str(values).replace("|", ";").replace(",", ";")
    return len({part.strip() for part in text.split(";") if part.strip()})
