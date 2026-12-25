
import { useEffect, useState, useCallback } from 'react'
import { downloadReport } from './downloadReport'

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

function History({
  onViewReport,
  refreshKey,
  token,
  onLogout
}) {

  const [history, setHistory] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [busyId, setBusyId] = useState(null)


  // AUTHENTICATED API REQUEST

  const authenticatedFetch = useCallback(
    async (endpoint, options = {}) => {

      const response = await fetch(
        `${API_URL}${endpoint}`,
        {
          ...options,

          headers: {
            ...options.headers,
            Authorization: `Bearer ${token}`
          }
        }
      )

      if (response.status === 401) {

        onLogout()

        throw new Error(
          'Session expired. Please log in again.'
        )

      }

      const data = await response.json()

      if (!response.ok) {

        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Unable to complete request.'
        )

      }

      return data

    },
    [token, onLogout]
  )


  // LOAD PRIVATE HISTORY

  const fetchHistory = useCallback(async () => {

    setLoading(true)
    setError('')

    try {

      const data = await authenticatedFetch(
        '/history'
      )

      setHistory(data.history || [])

    } catch (err) {

      setError(err.message)

    } finally {

      setLoading(false)

    }

  }, [authenticatedFetch])


  // REFRESH HISTORY

  useEffect(() => {

    if (token) {

      fetchHistory()

    }

  }, [refreshKey, token, fetchHistory])


  // VIEW SAVED REPORT

  async function viewReport(id) {

    setBusyId(id)
    setError('')

    try {

      const report = await authenticatedFetch(
        `/history/${id}`
      )

      onViewReport(report)

    } catch (err) {

      setError(err.message)

    } finally {

      setBusyId(null)

    }

  }


  // DOWNLOAD SAVED REPORT

  async function downloadSavedReport(id) {

    setBusyId(id)
    setError('')

    try {

      const report = await authenticatedFetch(
        `/history/${id}`
      )

      downloadReport(report)

    } catch (err) {

      setError(err.message)

    } finally {

      setBusyId(null)

    }

  }


  // DELETE SAVED REPORT

  async function deleteReport(id) {

    const confirmed = window.confirm(
      'Are you sure you want to delete this report?'
    )

    if (!confirmed) return

    setBusyId(id)
    setError('')

    try {

      await authenticatedFetch(
        `/history/${id}`,
        {
          method: 'DELETE'
        }
      )

      setHistory((previous) =>
        previous.filter((item) => item.id !== id)
      )

    } catch (err) {

      setError(err.message)

    } finally {

      setBusyId(null)

    }

  }


  // SCORE COLOR

  function getScoreColor(score) {

    if (score >= 75) return '#16a34a'

    if (score >= 50) return '#ca8a04'

    return '#dc2626'

  }


  // FORMAT DATE

  function formatDate(value) {

    if (!value) return 'Unknown date'

    const date = new Date(
      value.replace(' ', 'T') + 'Z'
    )

    return date.toLocaleString()

  }


  return (

    <section
      className="history-section"
      id="history"
    >

      <div className="history-header">

        <div>

          <h2>My Analysis History</h2>

          <p>
            View and manage your private resume reports.
          </p>

          <span className="private-history-badge">
            🔒 Private to your account
          </span>

        </div>

        <button
          className="refresh-btn"
          type="button"
          onClick={fetchHistory}
          disabled={loading || busyId !== null}
        >

          Refresh

        </button>

      </div>

      {error && (

        <p className="error-message" role="alert">
          {error}
        </p>

      )}

      {loading ? (

        <p className="history-empty">
          Loading your analysis history...
        </p>

      ) : history.length === 0 ? (

        <div className="history-empty">

          <h3>No previous analyses found</h3>

          <p>
            Analyze your first resume to create
            your personal analysis history.
          </p>

          <a
            href="#analyzer"
            className="history-start-btn"
          >
            Analyze a Resume
          </a>

        </div>

      ) : (

        <div className="history-grid">

          {history.map((item) => (

            <div
              className="history-card"
              key={item.id}
            >

              <div className="history-card-top">

                <div>

                  <h3>{item.filename}</h3>

                  <p>
                    {formatDate(item.created_at)}
                  </p>

                </div>

                <strong
                  className="history-score"
                  style={{
                    color: getScoreColor(
                      item.match_score
                    )
                  }}
                >

                  {item.match_score}%

                </strong>

              </div>

              <div className="history-progress">

                <div
                  style={{
                    width: `${Math.max(
                      0,
                      Math.min(100, item.match_score)
                    )}%`,

                    background: getScoreColor(
                      item.match_score
                    )
                  }}
                />

              </div>

              <p className="history-word-count">

                Words analyzed: {item.word_count}

              </p>

              <div className="history-actions">

                <button
                  type="button"
                  className="view-btn"
                  disabled={busyId !== null}
                  onClick={() =>
                    viewReport(item.id)
                  }
                >

                  View Report

                </button>

                <button
                  type="button"
                  className="history-download-btn"
                  disabled={busyId !== null}
                  onClick={() =>
                    downloadSavedReport(item.id)
                  }
                >

                  Download PDF

                </button>

                <button
                  type="button"
                  className="delete-btn"
                  disabled={busyId !== null}
                  onClick={() =>
                    deleteReport(item.id)
                  }
                >

                  Delete

                </button>

              </div>

            </div>

          ))}

        </div>

      )}

    </section>

  )

}

export default History
