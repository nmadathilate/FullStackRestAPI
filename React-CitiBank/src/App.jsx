import { useState } from 'react'
import './App.css'
import { Routes, Route, Outlet, Link } from 'react-router-dom'
import Header from './components/Header'
import HomePage from './pages/HomePage'
import UserPage from './pages/UserPage'
import LoginPage from './pages/LoginPage'
import SignupPage from './pages/SignupPage'
import AccountPage from './pages/AccountPage'
import AccountDetailPage from './pages/AccountDetailPage'

function Layout({ user, onLogout }) {
  return (
    <>
      <Header name="$$Nevins Get Rich Quick Bank$$" />
      <nav>
        <Link to="/">Home</Link> | <Link to="/users">Users</Link>
        {user ? (
          <>
            {' '}| <Link to="/account">My Account</Link>
            {' '}| Logged in as <strong>{user.first_name}</strong>{' '}
            <button type="button" onClick={onLogout}>Log out</button>
          </>
        ) : (
          <>
            {' '}| <Link to="/login">Log In</Link> | <Link to="/signup">Sign Up</Link>
          </>
        )}
      </nav>
      <Outlet /> {/* current page renders here */}
    </>
  )
}

function App() {
  // Who's logged in. null = nobody. Lives here so the nav and any page can read it.
  const [user, setUser] = useState(null)

  return (
    <Routes>
      <Route element={<Layout user={user} onLogout={() => setUser(null)} />}>
        <Route path="/" element={<HomePage />} />
        <Route path="/users" element={<UserPage />} />
        <Route path="/login" element={<LoginPage onLogin={setUser} />} />
        <Route path="/signup" element={<SignupPage />} />
        <Route path="/account" element={<AccountPage user={user} />} />
        <Route path="/account/:accountId" element={<AccountDetailPage user={user} />} />
      </Route>
    </Routes>
  )
}

export default App