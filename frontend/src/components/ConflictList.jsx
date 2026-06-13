export default function ConflictList({ conflicts, selectedId, onSelect }) {
  if (!conflicts.length) {
    return <div className="card empty">No conflicts to display</div>
  }

  return (
    <div className="conflict-list">
      {conflicts.map((c) => (
        <div
          key={c.id}
          className={`card conflict-item ${selectedId === c.id ? 'selected' : ''}`}
          onClick={() => onSelect(c)}
        >
          <div className="conflict-meta">
            <span className="conflict-element">{c.element}</span>
            <span className={`severity severity-${c.severity}`}>{c.severity}</span>
            <span className={`status status-${c.status}`}>{c.status}</span>
          </div>
          <div style={{ fontSize: '0.875rem', color: 'var(--text-muted)' }}>
            {c.domain} · {c.detection_method}
            {c.divergence_score != null && ` · divergence ${c.divergence_score}`}
          </div>
        </div>
      ))}
    </div>
  )
}
