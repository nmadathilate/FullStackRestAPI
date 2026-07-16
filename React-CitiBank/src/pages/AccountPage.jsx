import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { getAccounts, createAccount, deposit, withdraw } from '../api'
import './AccountPage.css'

// $1,234.50 with grouped thousands and always-two decimals.
function formatMoney(value) {
  return value.toLocaleString(undefined, {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })
}

function AccountPage({ user }) {
  const [accounts, setAccounts] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [amounts, setAmounts] = useState({})     // { [account_id]: "50" } — one input per account
  const [newType, setNewType] = useState('checking')

  // Load the user's accounts whenever the logged-in user changes.
  useEffect(() => {
    if (!user) return
    setLoading(true)
    getAccounts(user.id)
      .then((data) => setAccounts(data))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [user])

  // Not logged in: nothing to show.
  if (!user) {
    return (
      <div className="account-page">
        <p className="account-page__eyebrow">My Account</p>
        <h1 className="account-page__title">Welcome back</h1>
        <p className="acct-message">
          Please <Link to="/login">log in</Link> to view your accounts.
        </p>
      </div>
    )
  }

  if (loading) {
    return (
      <div className="account-page">
        <p className="acct-message">Loading your accounts…</p>
      </div>
    )
  }

  // Track the amount typed for a specific account.
  function setAmount(accountId, value) {
    setAmounts((prev) => ({ ...prev, [accountId]: value }))
  }

  // Replace one account in state with the updated version the API returns.
  function applyUpdatedAccount(updated) {
    setAccounts((prev) =>
      prev.map((a) => (a.account_id === updated.account_id ? updated : a))
    )
  }

  // Shared by both buttons: validate the amount, call the API, update state.
  async function runTransaction(action, accountId) {
    setError(null)
    const amount = parseFloat(amounts[accountId])
    if (!amount || amount <= 0) {
      setError('Enter an amount greater than 0')
      return
    }
    try {
      const updated = await action(accountId, { user_id: user.id, amount })
      applyUpdatedAccount(updated)
      setAmount(accountId, '')   // clear the input on success
    } catch (err) {
      setError(err.message)      // e.g. "Insufficient funds for withdrawal"
    }
  }

  async function handleCreateAccount() {
    setError(null)
    try {
      const account = await createAccount({
        user_id: user.id,
        account_type: newType,
        initial_balance: 0,
      })
      setAccounts((prev) => [...prev, account])
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div className="account-page">
      <p className="account-page__eyebrow">Nevins Get Rich Quick Bank</p>
      <h1 className="account-page__title">Hi {user.first_name}, here's your money</h1>
      <p className="account-page__subtitle">
        Move funds in and out of your accounts below.
      </p>

      {error && <div className="acct-alert" role="alert">{error}</div>}

      {accounts.length === 0 ? (
        <div className="acct-empty">
          <div className="acct-empty__icon">🏦</div>
          <p className="acct-empty__title">No accounts yet</p>
          <p>Open your first account below to start banking.</p>
        </div>
      ) : (
        <div className="account-grid">
          {accounts.map((account, i) => (
            <article
              key={account.account_id}
              className="account-card"
              style={{ animationDelay: `${i * 80}ms` }}
            >
              <Link
                to={`/account/${account.account_id}`}
                className={`account-card__face account-card__face--${account.account_type}`}
              >
                <p className="account-card__brand">NGRQ · Bank</p>
                <span className="account-card__chip">{account.account_type}</span>

                <p className="account-card__label">Available balance</p>
                <p className="account-card__balance">${formatMoney(account.balance)}</p>

                <p className="account-card__number">
                  •••• •••• •••• {String(account.account_id).padStart(4, '0')}
                </p>
                <span className="account-card__view">View transactions →</span>
              </Link>

              <div className="account-card__actions">
                <input
                  className="acct-input"
                  type="number"
                  min="0"
                  step="0.01"
                  placeholder="Amount"
                  aria-label={`Amount for ${account.account_type} account`}
                  value={amounts[account.account_id] || ''}
                  onChange={(e) => setAmount(account.account_id, e.target.value)}
                />
                <button
                  type="button"
                  className="acct-btn acct-btn--deposit"
                  onClick={() => runTransaction(deposit, account.account_id)}
                >
                  Deposit
                </button>
                <button
                  type="button"
                  className="acct-btn acct-btn--withdraw"
                  onClick={() => runTransaction(withdraw, account.account_id)}
                >
                  Withdraw
                </button>
              </div>
            </article>
          ))}
        </div>
      )}

      <div className="open-account">
        <h2 className="open-account__title">Open a new account</h2>
        <p className="open-account__hint">Choose a type to get started — it opens with a $0.00 balance.</p>
        <div className="open-account__row">
          <select
            className="acct-select"
            value={newType}
            onChange={(e) => setNewType(e.target.value)}
          >
            <option value="checking">Checking</option>
            <option value="savings">Savings</option>
          </select>
          <button
            type="button"
            className="acct-btn acct-btn--create"
            onClick={handleCreateAccount}
          >
            Create Account
          </button>
        </div>
      </div>
    </div>
  )
}

export default AccountPage
