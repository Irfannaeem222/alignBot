"""Rule-based conflict detection for numeric/spec contradictions."""

import re
from dataclasses import dataclass
from typing import Optional

# Patterns for extracting numeric values with optional units
NUMBER_PATTERN = re.compile(
    r"(\d+(?:\.\d+)?)\s*(m|mm|cm|kN|kN/m²|kN/m2|dB|l/s|l/s/person|W/m²K|W/m2K|spaces?|storeys?|%)?",
    re.IGNORECASE,
)

CONTRADICTION_KEYWORDS = [
    ("maximum", "minimum"),
    ("max", "min"),
    ("not permitted", "required"),
    ("not acceptable", "required"),
    ("encroaches", "permitted"),
    ("exceeds", "limit"),
    ("breach", "within"),
]

HIGH_GAP_RATIO = 0.3
MEDIUM_GAP_RATIO = 0.15


@dataclass
class RuleDetectionResult:
    is_conflict: bool
    severity: Optional[str] = None
    gap_ratio: Optional[float] = None
    reason: Optional[str] = None


def _normalize_unit(value: float, unit: str) -> float:
    unit = (unit or "").lower()
    if unit == "mm":
        return value / 1000
    if unit == "cm":
        return value / 100
    return value


def extract_numbers(text: str) -> list[tuple[float, str]]:
    results = []
    for match in NUMBER_PATTERN.finditer(text):
        val = float(match.group(1))
        unit = match.group(2) or ""
        results.append((_normalize_unit(val, unit), unit.lower()))
    return results


def _severity_from_gap(gap_ratio: float) -> str:
    if gap_ratio >= HIGH_GAP_RATIO:
        return "High"
    if gap_ratio >= MEDIUM_GAP_RATIO:
        return "Medium"
    return "Low"


def detect_rule_conflict(text_a: str, text_b: str) -> RuleDetectionResult:
    """Detect numeric/spec conflicts between two position texts."""
    nums_a = extract_numbers(text_a)
    nums_b = extract_numbers(text_b)

    # Compare numbers with compatible units
    for val_a, unit_a in nums_a:
        for val_b, unit_b in nums_b:
            if unit_a and unit_b and unit_a != unit_b:
                continue
            if val_a == 0 and val_b == 0:
                continue
            base = max(abs(val_a), abs(val_b), 1e-9)
            gap = abs(val_a - val_b) / base
            if gap >= MEDIUM_GAP_RATIO:
                return RuleDetectionResult(
                    is_conflict=True,
                    severity=_severity_from_gap(gap),
                    gap_ratio=gap,
                    reason=f"Numeric divergence: {val_a} vs {val_b} (gap ratio {gap:.2f})",
                )

    # Keyword-based contradictions
    lower_a = text_a.lower()
    lower_b = text_b.lower()
    for neg, pos in CONTRADICTION_KEYWORDS:
        if (neg in lower_a and pos in lower_b) or (pos in lower_a and neg in lower_b):
            return RuleDetectionResult(
                is_conflict=True,
                severity="Medium",
                gap_ratio=None,
                reason=f"Keyword contradiction detected ({neg}/{pos})",
            )

    # Explicit limit violations: "maximum X" in one vs value exceeding X in other
    max_match = re.search(r"max(?:imum)?\s+(?:of\s+)?(\d+(?:\.\d+)?)\s*(m|mm|cm)?", lower_b)
    if max_match:
        limit = float(max_match.group(1))
        unit = max_match.group(2) or ""
        limit = _normalize_unit(limit, unit)
        for val_a, unit_a in nums_a:
            if val_a > limit:
                gap = (val_a - limit) / max(limit, 1e-9)
                return RuleDetectionResult(
                    is_conflict=True,
                    severity=_severity_from_gap(gap),
                    gap_ratio=gap,
                    reason=f"Value {val_a} exceeds stated limit {limit}",
                )

    max_match_a = re.search(r"max(?:imum)?\s+(?:of\s+)?(\d+(?:\.\d+)?)\s*(m|mm|cm)?", lower_a)
    if max_match_a:
        limit = float(max_match_a.group(1))
        unit = max_match_a.group(2) or ""
        limit = _normalize_unit(limit, unit)
        for val_b, unit_b in nums_b:
            if val_b > limit:
                gap = (val_b - limit) / max(limit, 1e-9)
                return RuleDetectionResult(
                    is_conflict=True,
                    severity=_severity_from_gap(gap),
                    gap_ratio=gap,
                    reason=f"Value {val_b} exceeds stated limit {limit}",
                )

    return RuleDetectionResult(is_conflict=False)
