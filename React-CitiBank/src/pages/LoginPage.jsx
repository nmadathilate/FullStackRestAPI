import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { loginUser } from '../api'

function LoginPage({ onLogin }) {
  // Controlled inputs: React state is the source of truth for each field.
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState(null)
  const [submitting, setSubmitting] = useState(false)
  const navigate = useNavigate()

  async function handleSubmit(e) {
    e.preventDefault()        // stop the browser's default full-page reload
    setError(null)
    setSubmitting(true)
    try {
      const user = await loginUser({ username, password })
      if (onLogin) onLogin(user)   // hand the logged-in user up to App
      navigate('/')                // send them home on success
    } catch (err) {
      setError(err.message)        // e.g. "Invalid username or password"
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div>
      <h2>Log In</h2>
      <form onSubmit={handleSubmit}>
        <div>
          <label>
            Username{' '}
            <input
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
            />
          </label>
        </div>
        <div>
          <label>
            Password{' '}
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </label>
        </div>
        {error && <p style={{ color: 'red' }}>{error}</p>}
        <button type="submit" disabled={submitting}>
          {submitting ? 'Logging in…' : 'Log In'}
        </button>
      </form>
    </div>
  )
}

export default LoginPage