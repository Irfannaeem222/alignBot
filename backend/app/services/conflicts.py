import json
from typing import Optional

from sqlalchemy.orm import Session

from app.detection.detector import detect_conflict
from app.models import Conflict, Position, Suggestion
from app.services.rag import generate_ai_suggestions


def conflict_to_dict(conflict: Conflict) -> dict:
    agreed_map: dict[str, list] = {}
    suggestions = []
    for s in conflict.suggestions:
        try:
            agreed_by = json.loads(s.agreed_by or "[]")
        except json.JSONDecodeError:
            agreed_by = []
        suggestions.append(
            {
                "id": s.id,
                "conflict_id": s.conflict_id,
                "text": s.text,
                "source": s.source,
                "author_role": s.author_role,
                "retrieved_from": s.retrieved_from,
                "similarity_score": s.similarity_score,
                "agreed_by": agreed_by,
            }
        )

    return {
        "id": conflict.id,
        "element": conflict.element,
        "domain": conflict.domain,
        "position_a": {
            "role": conflict.position_a_role,
            "text": conflict.position_a_text,
        },
        "position_b": {
            "role": conflict.position_b_role,
            "text": conflict.position_b_text,
        },
        "detection_method": conflict.detection_method,
        "divergence_score": conflict.divergence_score,
        "severity": conflict.severity,
        "status": conflict.status,
        "chosen_resolution": conflict.chosen_resolution,
        "chosen_by_role": conflict.chosen_by_role,
        "resolution_source": conflict.resolution_source,
        "suggestions": suggestions,
        "created_at": conflict.created_at,
        "updated_at": conflict.updated_at,
    }


def get_conflicts(
    db: Session,
    status: Optional[str] = None,
    role: Optional[str] = None,
) -> list[Conflict]:
    query = db.query(Conflict)
    if status:
        query = query.filter(Conflict.status == status)
    if role:
        query = query.filter(
            (Conflict.position_a_role == role) | (Conflict.position_b_role == role)
        )
    return query.order_by(Conflict.created_at.desc()).all()


def get_conflict(db: Session, conflict_id: str) -> Optional[Conflict]:
    return db.query(Conflict).filter(Conflict.id == conflict_id).first()


def _create_conflict_with_suggestions(
    db: Session,
    element: str,
    domain: str,
    role_a: str,
    text_a: str,
    role_b: str,
    text_b: str,
    detection_method: str,
    divergence_score: Optional[float],
    severity: str,
) -> Conflict:
    conflict = Conflict(
        element=element,
        domain=domain,
        position_a_role=role_a,
        position_a_text=text_a,
        position_b_role=role_b,
        position_b_text=text_b,
        detection_method=detection_method,
        divergence_score=divergence_score,
        severity=severity,
        status="open",
    )
    db.add(conflict)
    db.flush()

    ai_suggestions = generate_ai_suggestions(db, element, text_a, text_b)
    for sug in ai_suggestions:
        db.add(
            Suggestion(
                conflict_id=conflict.id,
                text=sug.text,
                source="ai",
                retrieved_from=sug.retrieved_from,
                similarity_score=sug.similarity_score,
                agreed_by="[]",
            )
        )

    db.commit()
    db.refresh(conflict)
    return conflict


def submit_position(
    db: Session, role: str, element: str, domain: str, text: str
) -> dict:
    position = Position(role=role, element=element, domain=domain, text=text)
    db.add(position)
    db.flush()

    others = (
        db.query(Position)
        .filter(Position.element == element, Position.role != role)
        .order_by(Position.created_at.desc())
        .all()
    )

    result = {
        "id": position.id,
        "role": role,
        "element": element,
        "domain": domain,
        "text": text,
        "created_at": position.created_at,
        "conflict_detected": False,
        "conflict_id": None,
        "detection_method": None,
        "divergence_score": None,
        "severity": None,
    }

    for other in others:
        detection = detect_conflict(text, other.text)
        if not detection.is_conflict:
            continue

        existing = (
            db.query(Conflict)
            .filter(
                Conflict.element == element,
                Conflict.status.in_(["open", "escalated"]),
                (
                    (
                        (Conflict.position_a_role == role)
                        & (Conflict.position_b_role == other.role)
                    )
                    | (
                        (Conflict.position_a_role == other.role)
                        & (Conflict.position_b_role == role)
                    )
                ),
            )
            .first()
        )
        if existing:
            result["conflict_detected"] = True
            result["conflict_id"] = existing.id
            result["detection_method"] = existing.detection_method
            result["divergence_score"] = existing.divergence_score
            result["severity"] = existing.severity
            break

        conflict = _create_conflict_with_suggestions(
            db,
            element=element,
            domain=domain,
            role_a=role,
            text_a=text,
            role_b=other.role,
            text_b=other.text,
            detection_method=detection.detection_method,
            divergence_score=detection.divergence_score,
            severity=detection.severity,
        )
        result["conflict_detected"] = True
        result["conflict_id"] = conflict.id
        result["detection_method"] = conflict.detection_method
        result["divergence_score"] = conflict.divergence_score
        result["severity"] = conflict.severity
        break

    db.commit()
    return result


def add_stakeholder_suggestion(
    db: Session, conflict_id: str, role: str, text: str
) -> Optional[Suggestion]:
    conflict = get_conflict(db, conflict_id)
    if not conflict or conflict.status not in ("open", "escalated"):
        return None

    suggestion = Suggestion(
        conflict_id=conflict_id,
        text=text,
        source="stakeholder",
        author_role=role,
        agreed_by="[]",
    )
    db.add(suggestion)
    db.commit()
    db.refresh(suggestion)
    return suggestion


def agree_to_resolution(
    db: Session,
    conflict_id: str,
    role: str,
    suggestion_id: Optional[str] = None,
    resolution_text: Optional[str] = None,
) -> Optional[Conflict]:
    conflict = get_conflict(db, conflict_id)
    if not conflict:
        return None

    if conflict.status == "escalated":
        return None

    if suggestion_id:
        suggestion = (
            db.query(Suggestion).filter(Suggestion.id == suggestion_id).first()
        )
        if suggestion:
            resolution_text = suggestion.text
            try:
                agreed = json.loads(suggestion.agreed_by or "[]")
            except json.JSONDecodeError:
                agreed = []
            if role not in agreed:
                agreed.append(role)
            suggestion.agreed_by = json.dumps(agreed)

    if not resolution_text:
        resolution_text = conflict.chosen_resolution

    if not resolution_text:
        return None

    conflict.chosen_resolution = resolution_text
    conflict.resolution_source = (
        "ai" if suggestion_id else conflict.resolution_source or "stakeholder"
    )
    conflict.status = "resolved"
    db.commit()
    db.refresh(conflict)
    return conflict


def choose_resolution(
    db: Session,
    conflict_id: str,
    role: str,
    suggestion_id: Optional[str] = None,
    resolution_text: Optional[str] = None,
) -> Optional[Conflict]:
    """Stakeholder selects or proposes a resolution (before agreement step)."""
    conflict = get_conflict(db, conflict_id)
    if not conflict or conflict.status != "open":
        return None

    if suggestion_id:
        suggestion = (
            db.query(Suggestion).filter(Suggestion.id == suggestion_id).first()
        )
        if suggestion:
            resolution_text = suggestion.text
            conflict.resolution_source = (
                "ai" if suggestion.source == "ai" else "stakeholder"
            )
    elif resolution_text:
        conflict.resolution_source = "stakeholder"

    if resolution_text:
        conflict.chosen_resolution = resolution_text
        conflict.chosen_by_role = role
        db.commit()
        db.refresh(conflict)
    return conflict


def disagree_with_resolution(
    db: Session, conflict_id: str, role: str, reason: Optional[str] = None
) -> Optional[Conflict]:
    conflict = get_conflict(db, conflict_id)
    if not conflict or conflict.status != "open":
        return None

    conflict.status = "escalated"
    if reason:
        conflict.chosen_resolution = (
            f"{conflict.chosen_resolution or ''}\n\nDisagreement reason ({role}): {reason}"
        )
    db.commit()
    db.refresh(conflict)
    return conflict


def project_owner_decide(
    db: Session, conflict_id: str, resolution_text: str
) -> Optional[Conflict]:
    conflict = get_conflict(db, conflict_id)
    if not conflict or conflict.status != "escalated":
        return None

    conflict.chosen_resolution = resolution_text
    conflict.resolution_source = "project_owner"
    conflict.status = "resolved"
    db.commit()
    db.refresh(conflict)
    return conflict
