import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { signUp } from '../api'

function SignupPage() {
  // One state object holds every field. The field names match the backend's
  // UserCreate model exactly: username, password, first_name, last_name, email.
  const [form, setForm] = useState({
    first_name: '',
    last_name: '',
    email: '',
    username: '',
    password: '',
  })
  const [error, setError] = useState(null)
  const [submitting, setSubmitting] = useState(false)
  const navigate = useNavigate()

  // One change handler for all inputs, keyed by each input's `name` attribute.
  function handleChange(e) {
    const { name, value } = e.target
    setForm((prev) => ({ ...prev, [name]: value }))
  }

  async function handleSubmit(e) {
    e.preventDefault()
    setError(null)
    setSubmitting(true)
    try {
      await signUp(form)     // POST /users
      navigate('/login')     // account created — send them to log in
    } catch (err) {
      setError(err.message)  // e.g. "Username already exists" (409)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div>
      <h2>Sign Up</h2>
      <form onSubmit={handleSubmit}>
        <div>
          <label>
            First name{' '}
            <input name="first_name" value={form.first_name} onChange={handleChange} required />
          </label>
        </div>
        <div>
          <label>
            Last name{' '}
            <input name="last_name" value={form.last_name} onChange={handleChange} required />
          </label>
        </div>
        <div>
          <label>
            Email{' '}
            <input name="email" type="email" value={form.email} onChange={handleChange} required />
          </label>
        </div>
        <div>
          <label>
            Username{' '}
            <input name="username" value={form.username} onChange={handleChange} required />
          </label>
        </div>
        <div>
          <label>
            Password{' '}
            <input name="password" type="password" value={form.password} onChange={handleChange} required />
          </label>
        </div>
        {error && <p style={{ color: 'red' }}>{error}</p>}
        <button type="submit" disabled={submitting}>
          {submitting ? 'Creating…' : 'Sign Up'}
        </button>
      </form>
    </div>
  )
}

export default SignupPage