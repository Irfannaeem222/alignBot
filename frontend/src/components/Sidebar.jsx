const ROLES = [
  { id: 'Architect', label: 'Architect' },
  { id: 'Urban Planner', label: 'Urban Planner' },
  { id: 'Project Owner', label: 'Project Owner' },
]

function IconChat() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
      <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
    </svg>
  )
}

function IconAlert() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
      <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z" />
      <line x1="12" y1="9" x2="12" y2="13" />
      <line x1="12" y1="17" x2="12.01" y2="17" />
    </svg>
  )
}

function IconCheck() {
  return (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
      <path d="M22 11.08V12a10 10 0 1 1-5.93-9.14" />
      <polyline points="22 4 12 14.01 9 11.01" />
    </svg>
  )
}

export default function Sidebar({
  role,
  onRoleChange,
  activeNav,
  onNavChange,
  openConflictCount,
}) {
  const isProjectOwner = role === 'Project Owner'

  const navItems = isProjectOwner
    ? [{ id: 'escalated', label: 'Escalated', icon: IconAlert }]
    : [
        { id: 'chat', label: 'AlignBot', icon: IconChat },
        {
          id: 'conflicts',
          label: 'Conflicts',
          icon: IconAlert,
          badge: openConflictCount,
        },
        { id: 'resolved', label: 'Resolved', icon: IconCheck },
      ]

  return (
    <aside className="sidebar">
      <div className="sidebar-top">
        <div className="sidebar-brand">Align</div>

        <div className="sidebar-role">
          <label htmlFor="role-select">Viewing as</label>
          <select
            id="role-select"
            value={role}
            onChange={(e) => onRoleChange(e.target.value)}
          >
            {ROLES.map((r) => (
              <option key={r.id} value={r.id}>
                {r.label}
              </option>
            ))}
          </select>
        </div>

        <nav className="sidebar-nav">
          {navItems.map((item) => {
            const Icon = item.icon
            return (
              <button
                key={item.id}
                type="button"
                className={`sidebar-nav-item ${activeNav === item.id ? 'active' : ''}`}
                onClick={() => onNavChange(item.id)}
              >
                <Icon />
                <span>{item.label}</span>
                {item.badge > 0 && (
                  <span className="sidebar-badge">{item.badge}</span>
                )}
              </button>
            )
          })}
        </nav>
      </div>

      <div className="sidebar-footer">
        <span className="sidebar-footer-role">{role}</span>
      </div>
    </aside>
  )
}
