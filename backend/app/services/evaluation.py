"""Evaluation hooks for reporting detection and retrieval quality."""

import json
from collections import Counter

from sqlalchemy.orm import Session

from app.detection.detector import detect_conflict
from app.models import Conflict, Suggestion
from app.seed.loader import load_mock_positions


def run_detection_evaluation(db: Session) -> dict:
    """Evaluate detection on mock dataset — confusion counts."""
    mock_data = load_mock_positions()
    results = {
        "true_positives": 0,
        "false_positives": 0,
        "true_negatives": 0,
        "false_negatives": 0,
        "details": [],
    }

    for item in mock_data:
        detection = detect_conflict(item["text_a"], item["text_b"])
        predicted = detection.is_conflict
        expected = item["expected_conflict"]

        if predicted and expected:
            results["true_positives"] += 1
            label = "TP"
        elif predicted and not expected:
            results["false_positives"] += 1
            label = "FP"
        elif not predicted and expected:
            results["false_negatives"] += 1
            label = "FN"
        else:
            results["true_negatives"] += 1
            label = "TN"

        results["details"].append(
            {
                "element": item["element"],
                "label": label,
                "expected": expected,
                "predicted": predicted,
                "expected_method": item.get("expected_method"),
                "actual_method": detection.detection_method,
                "divergence_score": detection.divergence_score,
                "severity": detection.severity,
                "reason": detection.reason,
            }
        )

    return results


def build_evaluation_report(db: Session) -> dict:
    conflicts = db.query(Conflict).all()
    suggestions = db.query(Suggestion).filter(Suggestion.source == "ai").all()

    detection_logs = [
        {
            "conflict_id": c.id,
            "element": c.element,
            "detection_method": c.detection_method,
            "divergence_score": c.divergence_score,
            "severity": c.severity,
            "position_a_role": c.position_a_role,
            "position_b_role": c.position_b_role,
        }
        for c in conflicts
    ]

    role_flag_counts: Counter = Counter()
    for c in conflicts:
        role_flag_counts[c.position_a_role] += 1
        role_flag_counts[c.position_b_role] += 1

    retrieval_logs = [
        {
            "suggestion_id": s.id,
            "conflict_id": s.conflict_id,
            "retrieved_from": s.retrieved_from,
            "similarity_score": s.similarity_score,
            "text_preview": s.text[:120] + "..." if len(s.text) > 120 else s.text,
        }
        for s in suggestions
    ]

    mock_eval = run_detection_evaluation(db)

    return {
        "detection_logs": detection_logs,
        "total_conflicts": len(conflicts),
        "by_method": dict(Counter(c.detection_method for c in conflicts)),
        "by_severity": dict(Counter(c.severity for c in conflicts)),
        "by_status": dict(Counter(c.status for c in conflicts)),
        "role_flag_counts": dict(role_flag_counts),
        "retrieval_logs": retrieval_logs,
        "mock_dataset_evaluation": mock_eval,
    }
