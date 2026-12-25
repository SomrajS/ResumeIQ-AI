
import { useState } from 'react'
import './Auth.css'

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

function Auth({ onLogin }) {

  const [isLogin, setIsLogin] = useState(true)
  const [fullName, setFullName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  function switchMode() {

    setIsLogin(!isLogin)
    setError('')
    setSuccess('')
    setPassword('')
    setConfirmPassword('')
    setShowPassword(false)

  }

  async function handleSubmit(event) {

    event.preventDefault()

    setError('')
    setSuccess('')

    if (!email.trim() || !password) {

      setError('Please complete all required fields.')
      return

    }

    if (!isLogin) {

      if (fullName.trim().length < 2) {

        setError('Please enter your full name.')
        return

      }

      if (password.length < 8) {

        setError('Password must contain at least 8 characters.')
        return

      }

      if (password !== confirmPassword) {

        setError('Passwords do not match.')
        return

      }

    }

    setLoading(true)

    const endpoint = isLogin ? '/login' : '/register'

    const requestBody = isLogin
      ? {
          email: email.trim(),
          password: password
        }
      : {
          full_name: fullName.trim(),
          email: email.trim(),
          password: password
        }

    try {

      const response = await fetch(
        `${API_URL}${endpoint}`,
        {
          method: 'POST',

          headers: {
            'Content-Type': 'application/json'
          },

          body: JSON.stringify(requestBody)
        }
      )

      const data = await response.json()

      if (!response.ok) {

        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Please check your input and try again.'
        )

      }

      if (isLogin) {

        onLogin(data.user, data.access_token)

      } else {

        setIsLogin(true)

        setSuccess(
          'Account created successfully! Please log in.'
        )

        setPassword('')
        setConfirmPassword('')
        setShowPassword(false)

      }

    } catch (err) {

      setError(err.message || 'Something went wrong.')

    } finally {

      setLoading(false)

    }

  }

  return (

    <div className="auth-page">

      <div className="auth-brand">

        <h1>ResumeIQ AI</h1>

        <p>
          Your AI-powered career companion
        </p>

      </div>

      <div className="auth-card">

        <div className="auth-icon">

          {isLogin ? '🔐' : '👤'}

        </div>

        <h2>

          {isLogin
            ? 'Welcome Back'
            : 'Create Account'}

        </h2>

        <p className="auth-subtitle">

          {isLogin
            ? 'Log in to access your resume dashboard.'
            : 'Start improving your resume with AI.'}

        </p>

        <form onSubmit={handleSubmit}>

          {!isLogin && (

            <div className="auth-field">

              <label htmlFor="full-name">
                Full Name
              </label>

              <input
                id="full-name"
                type="text"
                placeholder="Enter your full name"
                value={fullName}
                onChange={(e) =>
                  setFullName(e.target.value)
                }
                maxLength={100}
                autoComplete="name"
                disabled={loading}
                required
              />

            </div>

          )}

          <div className="auth-field">

            <label htmlFor="auth-email">
              Email Address
            </label>

            <input
              id="auth-email"
              type="email"
              placeholder="Enter your email"
              value={email}
              onChange={(e) =>
                setEmail(e.target.value)
              }
              autoComplete="email"
              disabled={loading}
              required
            />

          </div>

          <div className="auth-field">

            <label htmlFor="auth-password">
              Password
            </label>

            <div className="password-wrapper">

              <input
                id="auth-password"
                type={showPassword ? 'text' : 'password'}
                placeholder="Enter your password"
                value={password}
                onChange={(e) =>
                  setPassword(e.target.value)
                }
                autoComplete={
                  isLogin
                    ? 'current-password'
                    : 'new-password'
                }
                maxLength={128}
                disabled={loading}
                required
              />

              <button
                type="button"
                className="show-password-btn"
                onClick={() =>
                  setShowPassword(!showPassword)
                }
                disabled={loading}
              >

                {showPassword ? 'Hide' : 'Show'}

              </button>

            </div>

          </div>

          {!isLogin && (

            <div className="auth-field">

              <label htmlFor="confirm-password">
                Confirm Password
              </label>

              <input
                id="confirm-password"
                type="password"
                placeholder="Confirm your password"
                value={confirmPassword}
                onChange={(e) =>
                  setConfirmPassword(e.target.value)
                }
                autoComplete="new-password"
                maxLength={128}
                disabled={loading}
                required
              />

            </div>

          )}

          {error && (

            <p className="auth-error" role="alert">

              {error}

            </p>

          )}

          {success && (

            <p className="auth-success" role="status">

              {success}

            </p>

          )}

          <button
            type="submit"
            className="auth-submit-btn"
            disabled={loading}
          >

            {loading
              ? 'Please wait...'
              : isLogin
                ? 'Login'
                : 'Create Account'}

          </button>

        </form>

        <div className="auth-switch">

          <span>

            {isLogin
              ? "Don't have an account?"
              : 'Already have an account?'}

          </span>

          <button
            type="button"
            onClick={switchMode}
            disabled={loading}
          >

            {isLogin ? 'Register' : 'Login'}

          </button>

        </div>

      </div>

      <p className="auth-footer">

        © 2026 ResumeIQ AI

      </p>

    </div>

  )

}

export default Auth
