import { useState } from 'react'
import { api } from '../api'

export default function ConflictDetail({ conflict, role, onUpdate }) {
  const [customSuggestion, setCustomSuggestion] = useState('')
  const [disagreeReason, setDisagreeReason] = useState('')
  const [ownerDecision, setOwnerDecision] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const isProjectOwner = role === 'Project Owner'
  const isStakeholder = !isProjectOwner
  const otherRole =
    conflict.position_a.role === role
      ? conflict.position_b.role
      : conflict.position_a.role

  const run = async (fn) => {
    setLoading(true)
    setError(null)
    try {
      await fn()
      await onUpdate(conflict.id)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  const chooseSuggestion = (suggestionId) =>
    run(() => api.chooseResolution(conflict.id, { role, suggestion_id: suggestionId }))

  const proposeOwn = () =>
    run(async () => {
      const sug = await api.proposeSuggestion(conflict.id, {
        role,
        text: customSuggestion,
      })
      await api.chooseResolution(conflict.id, {
        role,
        suggestion_id: sug.id,
      })
      setCustomSuggestion('')
    })

  const agree = () =>
    run(() =>
      api.agree(conflict.id, {
        role,
        resolution_text: conflict.chosen_resolution,
      }),
    )

  const disagree = () =>
    run(() =>
      api.disagree(conflict.id, {
        role,
        reason: disagreeReason || undefined,
      }),
    )

  const decide = () =>
    run(() =>
      api.decide(conflict.id, { resolution_text: ownerDecision }),
    )

  return (
    <div className="card">
      <div className="conflict-meta">
        <h3>{conflict.element}</h3>
        <span className={`severity severity-${conflict.severity}`}>
          {conflict.severity}
        </span>
        <span className={`status status-${conflict.status}`}>{conflict.status}</span>
      </div>

      <div className="detection-info">
        Detection: {conflict.detection_method}
        {conflict.divergence_score != null &&
          ` · Divergence score: ${conflict.divergence_score}`}
      </div>

      <div className="positions-grid">
        <div className="position-box">
          <div className="role">{conflict.position_a.role}</div>
          {conflict.position_a.text}
        </div>
        <div className="position-box">
          <div className="role">{conflict.position_b.role}</div>
          {conflict.position_b.text}
        </div>
      </div>

      {error && <div className="error-banner">{error}</div>}

      {conflict.chosen_resolution && (
        <div className="card" style={{ background: '#f0fdf4', marginTop: 16 }}>
          <strong>Chosen Resolution</strong>
          <p style={{ marginTop: 8 }}>{conflict.chosen_resolution}</p>
          {conflict.resolution_source && (
            <div className="suggestion-source">Source: {conflict.resolution_source}</div>
          )}
        </div>
      )}

      {conflict.status === 'open' && isStakeholder && (
        <>
          <h4 style={{ marginTop: 20, marginBottom: 12 }}>Suggestions</h4>
          {conflict.suggestions.map((s) => (
            <div
              key={s.id}
              className={`suggestion ${s.source}`}
            >
              <div>{s.text}</div>
              <div className="suggestion-source">
                {s.source === 'ai' && (
                  <>AI · Retrieved from: {s.retrieved_from} · Similarity: {s.similarity_score}</>
                )}
                {s.source === 'stakeholder' && <>Proposed by: {s.author_role}</>}
              </div>
              <div className="action-row">
                <button
                  className="btn btn-primary btn-sm"
                  disabled={loading}
                  onClick={() => chooseSuggestion(s.id)}
                >
                  Select This Resolution
                </button>
              </div>
            </div>
          ))}

          <div className="form-group" style={{ marginTop: 16 }}>
            <label>Propose Your Own Resolution</label>
            <textarea
              value={customSuggestion}
              onChange={(e) => setCustomSuggestion(e.target.value)}
              placeholder="Write your proposed resolution..."
            />
          </div>
          <button
            className="btn btn-secondary"
            disabled={loading || !customSuggestion.trim()}
            onClick={proposeOwn}
          >
            Submit & Select
          </button>

          {conflict.chosen_resolution && role !== conflict.chosen_by_role && (
            <div style={{ marginTop: 24, padding: 16, background: '#fafbfc', borderRadius: 8 }}>
              <strong>Agreement Step</strong>
              <p style={{ fontSize: '0.875rem', margin: '8px 0' }}>
                As {role}, review the resolution chosen by {otherRole}:
              </p>
              <div className="action-row">
                <button className="btn btn-success" disabled={loading} onClick={agree}>
                  Agree
                </button>
                <button className="btn btn-danger" disabled={loading} onClick={disagree}>
                  Disagree — Escalate
                </button>
              </div>
              <div className="form-group" style={{ marginTop: 12 }}>
                <input
                  value={disagreeReason}
                  onChange={(e) => setDisagreeReason(e.target.value)}
                  placeholder="Reason for disagreement (optional)"
                />
              </div>
            </div>
          )}
        </>
      )}

      {conflict.status === 'escalated' && isProjectOwner && (
        <div style={{ marginTop: 20 }}>
          <h4>Final Decision Required</h4>
          <div className="form-group">
            <textarea
              value={ownerDecision}
              onChange={(e) => setOwnerDecision(e.target.value)}
              placeholder="Enter your final resolution decision..."
            />
          </div>
          <button
            className="btn btn-primary"
            disabled={loading || !ownerDecision.trim()}
            onClick={decide}
          >
            Issue Final Decision
          </button>
        </div>
      )}

      {conflict.status === 'resolved' && (
        <div style={{ marginTop: 16, color: 'var(--success)', fontWeight: 500 }}>
          This conflict has been resolved.
        </div>
      )}
    </div>
  )
}
