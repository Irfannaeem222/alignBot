import { useCallback, useEffect, useState } from 'react'
import { api } from './api'
import ChatPanel from './components/ChatPanel'
import ConflictDetail from './components/ConflictDetail'
import ConflictList from './components/ConflictList'
import Sidebar from './components/Sidebar'

export default function App() {
  const [role, setRole] = useState('Urban Planner')
  const [nav, setNav] = useState('chat')
  const [conflicts, setConflicts] = useState([])
  const [openConflictCount, setOpenConflictCount] = useState(0)
  const [selectedConflict, setSelectedConflict] = useState(null)
  const [error, setError] = useState(null)
  const [health, setHealth] = useState(null)

  const isProjectOwner = role === 'Project Owner'

  const loadOpenCount = useCallback(async () => {
    try {
      const data = await api.getConflicts()
      const open = data.filter((c) => c.status === 'open' || c.status === 'escalated')
      setOpenConflictCount(open.length)
    } catch {
      setOpenConflictCount(0)
    }
  }, [])

  const loadConflicts = useCallback(async () => {
    try {
      setError(null)
      const data = isProjectOwner
        ? await api.getEscalated()
        : await api.getConflicts()

      if (nav === 'conflicts') {
        setConflicts(data.filter((c) => c.status === 'open' || c.status === 'escalated'))
      } else if (nav === 'resolved') {
        setConflicts(data.filter((c) => c.status === 'resolved'))
      } else if (nav === 'escalated') {
        setConflicts(data.filter((c) => c.status === 'escalated'))
      } else {
        setConflicts(data)
      }

      await loadOpenCount()
    } catch (e) {
      setError(e.message)
    }
  }, [nav, isProjectOwner, loadOpenCount])

  useEffect(() => {
    api.health().then(setHealth).catch(() => setHealth({ status: 'error' }))
    loadOpenCount()
  }, [loadOpenCount])

  useEffect(() => {
    if (nav !== 'chat') loadConflicts()
  }, [nav, loadConflicts])

  useEffect(() => {
    if (isProjectOwner) {
      setNav('escalated')
    } else if (nav === 'escalated') {
      setNav('chat')
    }
    setSelectedConflict(null)
  }, [isProjectOwner])

  const handleRoleChange = (newRole) => {
    setRole(newRole)
    setSelectedConflict(null)
    if (newRole === 'Project Owner') {
      setNav('escalated')
    } else {
      setNav('chat')
    }
  }

  const handlePositionSubmitted = async (result) => {
    await loadOpenCount()
    if (result.conflict_detected && result.conflict_id) {
      const detail = await api.getConflict(result.conflict_id)
      setSelectedConflict(detail)
    }
  }

  const handleConflictUpdate = async (id) => {
    await loadConflicts()
    if (id) {
      const detail = await api.getConflict(id)
      setSelectedConflict(detail)
    }
  }

  return (
    <div className="app-shell">
      <Sidebar
        role={role}
        onRoleChange={handleRoleChange}
        activeNav={nav}
        onNavChange={(id) => {
          setNav(id)
          setSelectedConflict(null)
        }}
        openConflictCount={openConflictCount}
      />

      <main className="main-content">
        {health && !health.embeddings_available && (
          <div className="error-banner">
            Embedding model unavailable: {health.embeddings_error}. Detection will not work.
          </div>
        )}

        {error && <div className="error-banner">{error}</div>}

        {nav === 'chat' && !isProjectOwner && (
          <ChatPanel
            role={role}
            onSubmitted={handlePositionSubmitted}
          />
        )}

        {(nav === 'conflicts' || nav === 'resolved' || nav === 'escalated') && (
          <div className="conflicts-view">
            <header className="page-header">
              <h1>
                {nav === 'conflicts' && 'Conflicts'}
                {nav === 'resolved' && 'Resolved'}
                {nav === 'escalated' && 'Escalated Conflicts'}
              </h1>
              <span className="chat-role-pill">{role}</span>
            </header>
            <div className="layout-split">
              <ConflictList
                conflicts={conflicts}
                selectedId={selectedConflict?.id}
                onSelect={setSelectedConflict}
              />
              {selectedConflict ? (
                <ConflictDetail
                  conflict={selectedConflict}
                  role={role}
                  onUpdate={handleConflictUpdate}
                />
              ) : (
                <div className="card empty">Select a conflict to view details</div>
              )}
            </div>
          </div>
        )}
      </main>
    </div>
  )
}
