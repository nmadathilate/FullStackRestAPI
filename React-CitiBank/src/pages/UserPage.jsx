import { useEffect, useState } from 'react'
import Header from '../components/Header'
import { getUsers } from '../api'

function UserPage() {
  const [users, setUsers] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

 // Runs once because dependency array is empty, fetches users from backend API
  useEffect(() => {
    getUsers()
      .then((data) => {
        setUsers(data)
        setLoading(false)
      })
      .catch((err) => {
        setError(err.message)
        setLoading(false)
      })
  }, [])

  // Render branches: error first, then loading, then the main content
  if (error) return <p> Error: {error}</p>
  if (loading) return <p> Loading...</p>
return (
  <>
    <h2>Users</h2>
    {users.length === 0 ? (
      <p>No users yet.</p>
    ) : (
      <ul>
        {users.map((user) => (
          <li key={user.id}>
            {user.first_name} {user.last_name} (@{user.username}) - {user.email}
          </li>
        ))}
      </ul>
    )}
  </>
)
}

export default UserPage