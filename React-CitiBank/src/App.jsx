import { useState, useEffect } from 'react'
import './App.css'
import { Routes, Route, Outlet, Link, Navigate} from 'react-router-dom'
import Header from './components/Header'
import HomePage from './pages/HomePage'
import UserPage from './pages/UserPage'
import LoginPage from './pages/LoginPage'
import SignupPage from './pages/SignupPage'
import AccountPage from './pages/AccountPage'
import AccountDetailPage from './pages/AccountDetailPage'
import { clearToken, setToken } from './api'

function RequiredAuth({ user, children }) {
    if (!user) {
        // Redirect to login page if not authenticated
        return <Navigate to="/login" replace />;
    }
    return children;
}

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
  const [user, setUser] = useState(() => {
    // Check localStorage for a logged-in user on initial load
    const storedUser = localStorage.getItem('user');
    return storedUser ? JSON.parse(storedUser) : null;
  });

  function handleLogin ({access_token, user }) {
    setToken(access_token); // Store the token for API requests
    localStorage.setItem('user', JSON.stringify(user)); // Store user info in localStorage
    setUser(user); // Update state
  }
  function handleLogout() {
    clearToken()
    localStorage.removeItem('user');
    setUser(null);
  }
  useEffect(() => {
    if (user) {
      localStorage.setItem('user', JSON.stringify(user));
    } else {
      localStorage.removeItem('user');
    }
  }, [user]);

  return (
    <Routes>
      <Route element={<Layout user={user} onLogout={handleLogout} />}>
        <Route path="/" element={<HomePage />} />
        <Route path="/users" element={<UserPage />} />
        <Route path="/login" element={<LoginPage onLogin={handleLogin} />} />
        <Route path="/signup" element={<SignupPage />} />
        <Route path="/account" element={<RequiredAuth user={user}><AccountPage user={user} /></RequiredAuth>} />
        <Route path="/account/:accountId" element={<RequiredAuth user={user}><AccountDetailPage user={user} /></RequiredAuth>} />
      </Route>
    </Routes>
  )
}

export default App