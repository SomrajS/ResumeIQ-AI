
import { useState, useEffect, useCallback, useRef } from 'react'
import { downloadReport } from './downloadReport'
import History from './History'
import Auth from './Auth'
import './App.css'

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

function App() {

  // =====================================
  // AUTHENTICATION STATES
  // =====================================

  const [user, setUser] = useState(null)
  const [token, setToken] = useState(null)

  const sessionRef = useRef(null)
  const requestRef = useRef(null)


  // =====================================
  // RESUME ANALYSIS STATES
  // =====================================

  const [resume, setResume] = useState(null)
  const [jobDescription, setJobDescription] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [refreshKey, setRefreshKey] = useState(0)


  // =====================================
  // LOGIN FUNCTION
  // =====================================

  function handleLogin(userData, accessToken) {

    sessionRef.current = accessToken

    setUser(userData)
    setToken(accessToken)

  }


  // =====================================
  // LOGOUT FUNCTION
  // =====================================

  const handleLogout = useCallback(() => {

    sessionRef.current = null

    requestRef.current?.abort()
    requestRef.current = null

    setUser(null)
    setToken(null)
    setResume(null)
    setJobDescription('')
    setResult(null)
    setError('')
    setLoading(false)
    setRefreshKey(0)

  }, [])


  // =====================================
  // STABLE HISTORY LOGOUT FUNCTION
  // =====================================

  const handleHistoryLogout = useCallback(() => {

    if (sessionRef.current === token) {

      handleLogout()

    }

  }, [token, handleLogout])


  // =====================================
  // AUTOMATIC SESSION EXPIRATION
  // =====================================

  useEffect(() => {

    if (!token) return

    let timer

    try {

      const payload = token.split('.')[1]

      const base64 = payload
        .replace(/-/g, '+')
        .replace(/_/g, '/')

      const paddedBase64 = base64.padEnd(
        Math.ceil(base64.length / 4) * 4,
        '='
      )

      const decoded = JSON.parse(
        atob(paddedBase64)
      )

      const remainingTime =
        decoded.exp * 1000 - Date.now()

      if (
        !Number.isFinite(remainingTime) ||
        remainingTime <= 0
      ) {

        handleLogout()
        return

      }

      timer = setTimeout(() => {

        if (sessionRef.current === token) {

          handleLogout()

        }

      }, remainingTime)

    } catch {

      handleLogout()

    }

    return () => clearTimeout(timer)

  }, [token, handleLogout])


  // =====================================
  // ANALYZE RESUME
  // =====================================

  async function handleAnalyze(event) {

    event.preventDefault()

    if (requestRef.current) return

    setError('')
    setResult(null)

    if (!resume || !jobDescription.trim()) {

      setError(
        'Please upload a resume and enter a job description.'
      )

      return

    }

    if (!resume.name.toLowerCase().endsWith('.pdf')) {

      setError('Please upload a PDF file.')

      return

    }

    if (resume.size > 5 * 1024 * 1024) {

      setError('Resume size must not exceed 5 MB.')

      return

    }

    if (!token) {

      handleLogout()

      return

    }

    setLoading(true)

    const activeToken = token

    const controller = new AbortController()

    requestRef.current = controller

    const formData = new FormData()

    formData.append('file', resume)

    formData.append(
      'job_description',
      jobDescription
    )

    try {

      const response = await fetch(
        `${API_URL}/analyze-resume`,
        {
          method: 'POST',

          headers: {
            Authorization: `Bearer ${activeToken}`
          },

          body: formData,

          signal: controller.signal
        }
      )

      if (sessionRef.current !== activeToken) {

        return

      }

      if (response.status === 401) {

        handleLogout()

        return

      }

      const data = await response.json()

      if (sessionRef.current !== activeToken) {

        return

      }

      if (!response.ok) {

        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Unable to analyze resume.'
        )

      }

      setResult(data)

      setRefreshKey(
        (previous) => previous + 1
      )

    } catch (err) {

      if (
        err.name !== 'AbortError' &&
        sessionRef.current === activeToken
      ) {

        setError(
          err.message || 'Something went wrong.'
        )

      }

    } finally {

      if (requestRef.current === controller) {

        requestRef.current = null

        setLoading(false)

      }

    }

  }


  // =====================================
  // DOWNLOAD PDF REPORT
  // =====================================

  function handleDownload() {

    if (!result || sessionRef.current !== token) {

      return

    }

    try {

      setError('')

      downloadReport(result)

    } catch {

      setError(
        'Unable to download the PDF report.'
      )

    }

  }


  // =====================================
  // VIEW SAVED REPORT
  // =====================================

  const handleViewReport = useCallback((report) => {

    if (
      !token ||
      sessionRef.current !== token
    ) {

      return

    }

    setError('')
    setResult(report)

    requestAnimationFrame(() => {

      if (sessionRef.current === token) {

        document
          .getElementById('results')
          ?.scrollIntoView({
            behavior: 'smooth'
          })

      }

    })

  }, [token])


  // =====================================
  // SHOW LOGIN OR REGISTRATION PAGE
  // =====================================

  if (!user || !token) {

    return <Auth onLogin={handleLogin} />

  }


  // =====================================
  // ANALYSIS RESULTS
  // =====================================

  const analysis = result?.analysis

  const score = Math.max(
    0,
    Math.min(
      100,
      Number(analysis?.match_score) || 0
    )
  )

  const scoreColor =
    score >= 75
      ? '#16a34a'
      : score >= 50
        ? '#eab308'
        : '#dc2626'


  return (

    <div className="website">

      {/* ================================= */}
      {/* NAVIGATION BAR                    */}
      {/* ================================= */}

      <nav className="navbar">

        <h2>ResumeIQ AI</h2>

        <div className="nav-links">

          <a href="#home">Home</a>

          <a href="#analyzer">Analyze</a>

          <a href="#history">History</a>

          <a href="#features">Features</a>

        </div>

        <div className="user-menu">

          <div className="user-avatar">

            {user.full_name.charAt(0).toUpperCase()}

          </div>

          <span className="user-name">

            {user.full_name}

          </span>

          <button
            type="button"
            className="logout-btn"
            onClick={handleLogout}
          >

            Logout

          </button>

        </div>

      </nav>


      {/* ================================= */}
      {/* HERO SECTION                      */}
      {/* ================================= */}

      <section className="hero" id="home">

        <span className="tag">

          AI-Powered Resume Analysis

        </span>

        <p className="welcome-message">

          Welcome, {user.full_name.split(' ')[0]}!

        </p>

        <h1>

          Land your dream job with a smarter resume.

        </h1>

        <p>

          Analyze your resume, discover missing skills
          and improve your job applications.

        </p>

      </section>


      {/* ================================= */}
      {/* RESUME ANALYZER                   */}
      {/* ================================= */}

      <form
        className="analyzer"
        id="analyzer"
        onSubmit={handleAnalyze}
      >

        <h2>Analyze Your Resume</h2>

        <div className="input-grid">

          <div className="input-section">

            <label htmlFor="resume">

              Upload Resume

            </label>

            <div className="upload-box">

              <p>Upload your PDF resume</p>

              <input
                id="resume"
                type="file"
                accept=".pdf,application/pdf"
                disabled={loading}
                onChange={(e) =>
                  setResume(
                    e.target.files[0] || null
                  )
                }
              />

              {resume && (

                <p>{resume.name}</p>

              )}

              <small>

                PDF only Â· Maximum 5 MB

              </small>

            </div>

          </div>


          <div className="input-section">

            <label htmlFor="job">

              Job Description

            </label>

            <textarea
              id="job"
              placeholder="Paste the job description here..."
              value={jobDescription}
              disabled={loading}
              maxLength={15000}
              onChange={(e) =>
                setJobDescription(e.target.value)
              }
            />

          </div>

        </div>

        <p className="privacy-note">
  ResumeIQ AI is a portfolio demonstration project.
  Resume text and job descriptions are sent to Google Gemini
  for AI analysis. Free-tier AI services may use submitted
  content to improve their services.
  Generated reports and filenames are stored in your account's
  analysis history and can be deleted from the History section.
  Please use anonymized or sample resumes only.
  Do not upload confidential or sensitive personal information.
</p>

        <button
          className="analyze-btn"
          type="submit"
          disabled={loading}
        >

          {loading
            ? 'AI is analyzing your resume...'
            : 'Analyze My Resume'}

        </button>

        {loading && (

          <p
            className="loading-message"
            role="status"
          >

            Please wait while our AI evaluates your resume.

          </p>

        )}

        {error && !analysis && (

          <p
            className="error-message"
            role="alert"
          >

            {error}

          </p>

        )}

      </form>


      {/* ================================= */}
      {/* AI ANALYSIS RESULTS               */}
      {/* ================================= */}

      {analysis && (

        <section
          className="result-card"
          id="results"
        >

          <div className="result-header">

            <h2>AI Resume Analysis Report</h2>

            <p>

              <strong>File:</strong> {result.filename}

            </p>

            <p>

              <strong>Words Analyzed:</strong>{' '}

              {result.word_count}

            </p>

            <p className="success-message">

              AI analysis completed successfully!

            </p>

            {result.saved_to_history === true && (

              <p className="success-message">

                Report saved to your private analysis history.

              </p>

            )}

            {result.saved_to_history === false && (

              <p className="error-message">

                Report could not be saved to history.
                You can still download it.

              </p>

            )}

            <button
              className="download-btn"
              type="button"
              onClick={handleDownload}
            >

              {"\u2193"} Download PDF Report

            </button>

            {error && (

              <p
                className="error-message"
                role="alert"
              >

                {error}

              </p>

            )}

          </div>


          {/* ================================= */}
          {/* MATCH SCORE                       */}
          {/* ================================= */}

          <div className="score-section">

            <h3>Resume Match Score</h3>

            <div
              className="score-circle"
              role="img"
              aria-label={`Estimated match score: ${score}%`}
              style={{
                background: `conic-gradient(
                  ${scoreColor} ${score}%,
                  #e5e7eb 0
                )`,
                width: '160px',
                height: '160px',
                borderRadius: '50%',
                display: 'grid',
                placeItems: 'center',
                margin: '20px auto'
              }}
            >

              <div
                className="score-inner"
                style={{
                  background: '#ffffff',
                  width: '136px',
                  height: '136px',
                  borderRadius: '50%',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'center',
                  alignItems: 'center'
                }}
              >

                <strong
                  style={{
                    fontSize: '38px',
                    color: scoreColor
                  }}
                >

                  {score}%

                </strong>

                <span>Match Score</span>

              </div>

            </div>

            <h3 style={{ color: scoreColor }}>

              {score >= 75
                ? 'Strong Match'
                : score >= 50
                  ? 'Moderate Match'
                  : 'Needs Improvement'}

            </h3>

            <p>

              AI-estimated job compatibility,
              not an official ATS score.

            </p>

          </div>


          {/* ================================= */}
          {/* PROFESSIONAL SUMMARY              */}
          {/* ================================= */}

          <div className="analysis-summary">

            <h3>Professional Summary</h3>

            <p>{analysis.summary}</p>

          </div>


          {/* ================================= */}
          {/* SKILL ANALYSIS                    */}
          {/* ================================= */}

          <div className="analysis-grid">

            <div className="analysis-card matching-card">

              <h3>Matching Skills</h3>

              <ul>

                {(analysis.matching_skills || []).map(
                  (skill, index) => (

                    <li key={index}>

                      âœ“ {skill}

                    </li>

                  )
                )}

              </ul>

            </div>


            <div className="analysis-card missing-card">

              <h3>Missing Skills</h3>

              <ul>

                {(analysis.missing_skills || []).map(
                  (skill, index) => (

                    <li key={index}>

                      âœ• {skill}

                    </li>

                  )
                )}

              </ul>

            </div>


            <div className="analysis-card strengths-card">

              <h3>Resume Strengths</h3>

              <ul>

                {(analysis.strengths || []).map(
                  (strength, index) => (

                    <li key={index}>

                      {strength}

                    </li>

                  )
                )}

              </ul>

            </div>


            <div className="analysis-card weaknesses-card">

              <h3>Areas for Improvement</h3>

              <ul>

                {(analysis.weaknesses || []).map(
                  (weakness, index) => (

                    <li key={index}>

                      {weakness}

                    </li>

                  )
                )}

              </ul>

            </div>

          </div>


          {/* ================================= */}
          {/* AI RECOMMENDATIONS                */}
          {/* ================================= */}

          <div className="recommendations-card">

            <h3>AI Recommendations</h3>

            <ol>

              {(analysis.recommendations || []).map(
                (recommendation, index) => (

                  <li key={index}>

                    {recommendation}

                  </li>

                )
              )}

            </ol>

          </div>


          {/* ================================= */}
          {/* INTERVIEW QUESTIONS               */}
          {/* ================================= */}

          <div className="interview-card">

            <h3>Personalized Interview Questions</h3>

            <ol>

              {(analysis.interview_questions || []).map(
                (question, index) => (

                  <li key={index}>

                    {question}

                  </li>

                )
              )}

            </ol>

          </div>

          <p className="privacy-note">

            AI-generated results may contain errors.
            Review all suggestions before using them.

          </p>

        </section>

      )}


      {/* ================================= */}
      {/* PRIVATE ANALYSIS HISTORY          */}
      {/* ================================= */}

      <History
        key={token}
        onViewReport={handleViewReport}
        refreshKey={refreshKey}
        token={token}
        onLogout={handleHistoryLogout}
      />


      {/* ================================= */}
      {/* WEBSITE FEATURES                  */}
      {/* ================================= */}

      <section
        className="features"
        id="features"
      >

        <div className="feature-card">

          <h3>Match Score</h3>

          <p>

            Estimate your resume's job compatibility.

          </p>

        </div>


        <div className="feature-card">

          <h3>Skill Gap Analysis</h3>

          <p>

            Identify important missing skills.

          </p>

        </div>


        <div className="feature-card">

          <h3>AI Suggestions</h3>

          <p>

            Get personalized resume recommendations.

          </p>

        </div>


        <div className="feature-card">

          <h3>Interview Preparation</h3>

          <p>

            Practice AI-generated interview questions.

          </p>

        </div>


        <div className="feature-card">

          <h3>Private Analysis History</h3>

          <p>

            Access and manage your personal resume reports.

          </p>

        </div>


        <div className="feature-card">

          <h3>PDF Reports</h3>

          <p>

            Download personalized analysis reports.

          </p>

        </div>


        <div className="feature-card">

          <h3>Secure Authentication</h3>

          <p>

            Protect your account with password hashing
            and JWT authentication.

          </p>

        </div>

      </section>


      {/* ================================= */}
      {/* FOOTER                            */}
      {/* ================================= */}

      <footer>

        Â© 2026 ResumeIQ AI

      </footer>

    </div>

  )

}

export default App
