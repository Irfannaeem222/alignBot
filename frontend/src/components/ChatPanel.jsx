import { useEffect, useRef, useState } from 'react'
import { api } from '../api'

const SUGGESTED_PROMPTS = [
  {
    label: 'The building height must not exceed 12m',
    element: 'Building Height',
    domain: 'Planning',
    text: 'The building height must not exceed 12m',
  },
  {
    label: 'Block B needs a fire escape structural review',
    element: 'Fire Escape Stair',
    domain: 'Fire Safety',
    text: 'Block B needs a fire escape structural review',
  },
  {
    label: 'Parking provision depends on the final unit count',
    element: 'Car Parking',
    domain: 'Planning',
    text: 'Parking provision depends on the final unit count',
  },
]

function inferFromText(text) {
  const rules = [
    { pattern: /foundation|bearing|disturbance/i, element: 'Foundation Depth', domain: 'Structural' },
    { pattern: /building height|storey|stories/i, element: 'Building Height', domain: 'Planning' },
    { pattern: /fire escape|means of escape/i, element: 'Fire Escape Stair', domain: 'Fire Safety' },
    { pattern: /parking|car park/i, element: 'Car Parking', domain: 'Planning' },
    { pattern: /glazing|u-value|window/i, element: 'Glazing Specification', domain: 'Environmental' },
    { pattern: /distribution board|electrical panel/i, element: 'Distribution Board', domain: 'Electrical' },
  ]

  for (const rule of rules) {
    if (rule.pattern.test(text)) {
      return { element: rule.element, domain: rule.domain }
    }
  }

  const trimmed = text.trim()
  const short =
    trimmed.length > 40 ? trimmed.slice(0, 40).trim() + '…' : trimmed
  return { element: short || 'Design Element', domain: 'General' }
}

export default function ChatPanel({ role, onSubmitted }) {
  const [messages, setMessages] = useState([
    {
      type: 'bot',
      text: "Hello! I'm AlignBot. Describe your position on any design element and I'll detect conflicts with other stakeholders' positions in real time.",
    },
  ])
  const [text, setText] = useState('')
  const [pendingMeta, setPendingMeta] = useState(null)
  const [loading, setLoading] = useState(false)
  const messagesEndRef = useRef(null)
  const inputRef = useRef(null)

  useEffect(() => {
    setMessages([
      {
        type: 'bot',
        text: "Hello! I'm AlignBot. Describe your position on any design element and I'll detect conflicts with other stakeholders' positions in real time.",
      },
    ])
    setText('')
    setPendingMeta(null)
  }, [role])

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const submitText = async (messageText, meta = null) => {
    const trimmed = messageText.trim()
    if (!trimmed || loading) return

    const { element, domain } = meta || pendingMeta || inferFromText(trimmed)

    setMessages((m) => [...m, { type: 'user', text: trimmed }])
    setText('')
    setPendingMeta(null)
    setLoading(true)

    try {
      const result = await api.submitPosition({
        role,
        element,
        domain,
        text: trimmed,
      })

      if (result.conflict_detected) {
        setMessages((m) => [
          ...m,
          {
            type: 'bot',
            text: `Conflict detected on "${element}" (${result.severity} severity, ${result.detection_method} detection${result.divergence_score != null ? `, divergence ${result.divergence_score}` : ''}). View it in Conflicts to review suggestions and resolve.`,
          },
        ])
        onSubmitted(result)
      } else {
        setMessages((m) => [
          ...m,
          {
            type: 'bot',
            text: `Position recorded for "${element}". No conflict detected with other stakeholders' positions yet.`,
          },
        ])
        onSubmitted(result)
      }
    } catch (err) {
      setMessages((m) => [...m, { type: 'bot', text: `Error: ${err.message}` }])
    } finally {
      setLoading(false)
      inputRef.current?.focus()
    }
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    submitText(text)
  }

  const usePrompt = (prompt) => {
    setText(prompt.label)
    setPendingMeta({ element: prompt.element, domain: prompt.domain })
    inputRef.current?.focus()
  }

  return (
    <div className="chat-panel">
      <header className="chat-header">
        <h1>AlignBot</h1>
        <span className="chat-role-pill">{role}</span>
      </header>

      <div className="chat-body">
        <div className="chat-messages">
          {messages.map((msg, i) => (
            <div key={i} className={`chat-msg ${msg.type}`}>
              {msg.text}
            </div>
          ))}
          {loading && (
            <div className="chat-msg bot chat-msg-loading">Checking for conflicts…</div>
          )}
          <div ref={messagesEndRef} />
        </div>
      </div>

      <footer className="chat-footer">
        <div className="chat-suggestions">
          {SUGGESTED_PROMPTS.map((prompt) => (
            <button
              key={prompt.label}
              type="button"
              className="chat-suggestion-pill"
              onClick={() => usePrompt(prompt)}
              disabled={loading}
            >
              {prompt.label}
            </button>
          ))}
        </div>

        <form className="chat-input-row" onSubmit={handleSubmit}>
          <input
            ref={inputRef}
            type="text"
            value={text}
            onChange={(e) => {
              setText(e.target.value)
              if (!e.target.value.trim()) setPendingMeta(null)
            }}
            placeholder="Describe your position on a design element..."
            disabled={loading}
          />
          <button
            type="submit"
            className="chat-send-btn"
            disabled={loading || !text.trim()}
            aria-label="Send"
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <line x1="22" y1="2" x2="11" y2="13" />
              <polygon points="22 2 15 22 11 13 2 9 22 2" />
            </svg>
          </button>
        </form>
      </footer>
    </div>
  )
}
