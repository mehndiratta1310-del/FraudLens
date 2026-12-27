
import { useState } from 'react'
import './index.css'
import './App.css'
import TransactionChart from './components/TransactionChart'

const initialAlerts = [
  {
    id: 'TXN-20481',
    title: 'Unusual transaction',
    time: '2 min ago',
    amount: '₹48,500',
    risk: 'High',
    score: 96,
    reason: 'Transaction amount is significantly higher than the usual spending pattern.',
    status: 'Pending',
    notes: '',
  },
  {
    id: 'TXN-20476',
    title: 'Suspicious activity',
    time: '18 min ago',
    amount: '₹12,800',
    risk: 'Medium',
    score: 74,
    reason: 'Transaction activity differs from the account’s usual behaviour.',
    status: 'Reviewing',
    notes: '',
  },
  {
    id: 'TXN-20469',
    title: 'Unusual spending',
    time: '34 min ago',
    amount: '₹32,000',
    risk: 'High',
    score: 91,
    reason: 'Multiple unusual spending signals were detected in this transaction.',
    status: 'Pending',
    notes: '',
  },
]

function App() {
  const [theme, setTheme] = useState('light')
  const [alerts, setAlerts] = useState(initialAlerts)
  const [selectedAlert, setSelectedAlert] = useState(null)
  const [noteInput, setNoteInput] = useState({})

  const updateAlert = (id, updates) => {
    setAlerts((current) =>
      current.map((alert) =>
        alert.id === id ? { ...alert, ...updates } : alert
      )
    )
  }

  const saveNote = (id) => {
    updateAlert(id, { notes: noteInput[id] || '' })
  }

  return (
    <div className="app" data-theme={theme}>
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">F</div>
          <span>Fraud<span className="brand-light">Lens</span></span>
        </div>

        <p className="nav-label">WORKSPACE</p>

        <nav>
          <div className="nav-item active">◫ <span>Overview</span></div>
          <div className="nav-item">▤ <span>Transactions</span></div>
          <div className="nav-item">⚑ <span>Fraud Alerts</span></div>
          <div className="nav-item">◷ <span>Analytics</span></div>
          <div className="nav-item">⌕ <span>Investigations</span></div>
        </nav>

        <div className="sidebar-bottom">
          <p className="nav-label">PREFERENCES</p>
          <div className="nav-item">⚙ <span>Settings</span></div>

          <div className="profile">
            <div className="avatar">FL</div>
            <div>
              <strong>FraudLens Team</strong>
              <small>Administrator</small>
            </div>
          </div>
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <div>
            <span className="breadcrumb">Workspace / Overview</span>
            <h2>Dashboard</h2>
          </div>

          <div className="theme-picker">
            <button
              className={theme === 'light' ? 'theme-btn selected' : 'theme-btn'}
              onClick={() => setTheme('light')}
            >
              ☀ Light
            </button>

            <button
              className={theme === 'dark' ? 'theme-btn selected' : 'theme-btn'}
              onClick={() => setTheme('dark')}
            >
              ☾ Dark
            </button>
          </div>
        </header>

        <section className="welcome">
          <div>
            <span className="eyebrow">FINANCIAL INTELLIGENCE PLATFORM</span>
            <h1>See the signals.<br /><span>Stop the fraud.</span></h1>
            <p>Your financial activity, monitored intelligently.</p>
          </div>
          <div className="welcome-mark">F</div>
        </section>

        <section className="section-heading">
          <div>
            <h3>Overview</h3>
            <p>Here's what's happening with your transactions.</p>
          </div>
          <span className="live-tag">● DEMO DATA</span>
        </section>

        <section className="stats-grid">
          <article className="stat-card">
            <span>Total transactions</span>
            <h2>24,891</h2>
            <small>↑ 12.8% <span>vs last month</span></small>
          </article>

          <article className="stat-card">
            <span>Fraud detected</span>
            <h2>1,284</h2>
            <small className="purple-text">5.16% <span>of all transactions</span></small>
          </article>

          <article className="stat-card">
            <span>High-risk alerts</span>
            <h2>86</h2>
            <small className="red-text">Needs attention</small>
          </article>

          <article className="stat-card gradient-card">
            <span>Detection rate</span>
            <h2>98.2%</h2>
            <small>Model performance</small>
          </article>
        </section>

        <section className="bottom-grid">
          <article className="panel">
            <div className="panel-heading">
              <div>
                <h3>Fraud activity</h3>
                <p>Transaction monitoring overview</p>
              </div>
              <span className="period">Last 7 days ▾</span>
            </div>

            <div className="chart-placeholder">
              <TransactionChart />
              <div className="chart-legend">
                <span><i className="legend-purple" /> Transactions</span>
                <span><i className="legend-blue" /> Flagged</span>
              </div>
            </div>
          </article>

          <article className="panel">
            <div className="panel-heading">
              <div>
                <h3>Recent alerts</h3>
                <p>Transactions requiring attention</p>
              </div>
              <span className="view-all">View all →</span>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
              {alerts.map((alert) => (
                <div
                  key={alert.id}
                  className="alert-row"
                  style={{
                    display: 'flex',
                    flexWrap: 'wrap',
                    alignItems: 'center',
                    gap: '12px',
                    padding: '14px 0',
                    borderBottom: '1px solid var(--border)',
                  }}
                >
                  <div className="alert-icon">!</div>

                  <div style={{ flex: '1 1 120px', minWidth: 0 }}>
                    <strong>{alert.title}</strong>
                    <small style={{ display: 'block' }}>
                      {alert.id} · {alert.time}
                    </small>
                    <small style={{ display: 'block', marginTop: '5px' }}>
                      {alert.amount}
                    </small>
                  </div>

                  <div style={{ textAlign: 'center' }}>
                    <strong>{alert.score}%</strong>
                    <small style={{ display: 'block' }}>Risk score</small>
                  </div>

                  <span className={`risk ${alert.risk.toLowerCase()}`}>
                    {alert.risk}
                  </span>

                  <span
                    style={{
                      fontSize: '11px',
                      fontWeight: 600,
                      color:
                        alert.status === 'Resolved'
                          ? '#16A34A'
                          : alert.status === 'Reviewing'
                            ? '#D97706'
                            : 'var(--muted)',
                    }}
                  >
                    ● {alert.status}
                  </span>

                  <button
                    type="button"
                    onClick={() =>
                      setSelectedAlert(
                        selectedAlert === alert.id ? null : alert.id
                      )
                    }
                    style={{
                      border: '1px solid var(--border)',
                      background: 'var(--soft)',
                      color: 'var(--primary)',
                      borderRadius: '8px',
                      padding: '8px 12px',
                      fontSize: '12px',
                      fontWeight: 600,
                      cursor: 'pointer',
                    }}
                  >
                    {selectedAlert === alert.id ? 'Close' : 'Investigate'}
                  </button>

                  {selectedAlert === alert.id && (
                    <div
                      style={{
                        flexBasis: '100%',
                        padding: '16px',
                        borderRadius: '12px',
                        background: 'var(--soft)',
                        marginTop: '4px',
                      }}
                    >
                      <strong>Investigation overview</strong>

                      <p style={{ fontSize: '13px', margin: '8px 0' }}>
                        {alert.reason}
                      </p>

                      <small>Transaction ID: {alert.id}</small>

                      <div style={{ marginTop: '16px' }}>
                        <label
                          style={{
                            display: 'block',
                            fontSize: '12px',
                            fontWeight: 600,
                            marginBottom: '7px',
                          }}
                        >
                          Investigation status
                        </label>

                        <select
                          value={alert.status}
                          onChange={(e) =>
                            updateAlert(alert.id, { status: e.target.value })
                          }
                          style={{
                            width: '100%',
                            padding: '10px',
                            borderRadius: '8px',
                            border: '1px solid var(--border)',
                            background: 'var(--surface)',
                            color: 'var(--text)',
                          }}
                        >
                          <option>Pending</option>
                          <option>Reviewing</option>
                          <option>Resolved</option>
                        </select>
                      </div>

                      <div style={{ marginTop: '14px' }}>
                        <label
                          style={{
                            display: 'block',
                            fontSize: '12px',
                            fontWeight: 600,
                            marginBottom: '7px',
                          }}
                        >
                          Analyst notes
                        </label>

                        <textarea
                          value={noteInput[alert.id] ?? alert.notes}
                          onChange={(e) =>
                            setNoteInput((current) => ({
                              ...current,
                              [alert.id]: e.target.value,
                            }))
                          }
                          placeholder="Add your investigation findings..."
                          rows={3}
                          style={{
                            width: '100%',
                            padding: '10px',
                            borderRadius: '8px',
                            border: '1px solid var(--border)',
                            background: 'var(--surface)',
                            color: 'var(--text)',
                            resize: 'vertical',
                          }}
                        />

                        <button
                          type="button"
                          onClick={() => saveNote(alert.id)}
                          style={{
                            marginTop: '8px',
                            padding: '9px 14px',
                            border: 'none',
                            borderRadius: '8px',
                            background: 'var(--primary)',
                            color: '#fff',
                            fontWeight: 600,
                            cursor: 'pointer',
                          }}
                        >
                          Save notes
                        </button>
                      </div>

                      <button
                        type="button"
                        onClick={() =>
                          updateAlert(alert.id, { status: 'Resolved' })
                        }
                        disabled={alert.status === 'Resolved'}
                        style={{
                          marginTop: '12px',
                          padding: '9px 14px',
                          border: 'none',
                          borderRadius: '8px',
                          background:
                            alert.status === 'Resolved' ? '#16A34A' : 'var(--primary)',
                          color: '#fff',
                          fontWeight: 600,
                          cursor:
                            alert.status === 'Resolved' ? 'default' : 'pointer',
                          opacity: alert.status === 'Resolved' ? 0.7 : 1,
                        }}
                      >
                        {alert.status === 'Resolved'
                          ? '✓ Resolved'
                          : 'Mark as resolved'}
                      </button>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </article>
        </section>

        <footer>FraudLens © 2026 · Intelligent fraud detection</footer>
      </main>
    </div>
  )
}

export default App
