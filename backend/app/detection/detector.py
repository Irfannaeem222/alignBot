"""Combined conflict detection pipeline."""

from dataclasses import dataclass
from typing import Optional

from app.detection.rule_based import detect_rule_conflict
from app.detection.semantic import detect_semantic_conflict


@dataclass
class DetectionResult:
    is_conflict: bool
    detection_method: Optional[str] = None
    divergence_score: Optional[float] = None
    severity: Optional[str] = None
    reason: Optional[str] = None


def detect_conflict(text_a: str, text_b: str) -> DetectionResult:
    """
    Run rule-based detection first; if no conflict, try semantic.
    Records which method flagged the conflict.
    """
    rule_result = detect_rule_conflict(text_a, text_b)
    if rule_result.is_conflict:
        return DetectionResult(
            is_conflict=True,
            detection_method="rule",
            divergence_score=None,
            severity=rule_result.severity,
            reason=rule_result.reason,
        )

    semantic_result = detect_semantic_conflict(text_a, text_b)
    if semantic_result.is_conflict:
        return DetectionResult(
            is_conflict=True,
            detection_method="semantic",
            divergence_score=semantic_result.divergence_score,
            severity=semantic_result.severity,
            reason=semantic_result.reason,
        )

    return DetectionResult(is_conflict=False)
