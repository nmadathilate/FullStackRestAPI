import { useState, useEffect } from 'react'
import { Link, useParams } from 'react-router-dom'
import { getAccount } from '../api'
import './AccountPage.css'

function formatMoney(value) {
  return value.toLocaleString(undefined, {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })
}

function AccountDetailPage({ user }) {
  const { accountId } = useParams()
  const [account, setAccount] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    setLoading(true)
    getAccount(accountId)
      .then((data) => setAccount(data))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [accountId])

  if (!user) {
    return (
      <div className="account-page">
        <p className="account-page__eyebrow">Transactions</p>
        <p className="acct-message">
          Please <Link to="/login">log in</Link> to view this account.
        </p>
      </div>
    )
  }

  if (loading) {
    return (
      <div className="account-page">
        <p className="acct-message">Loading…</p>
      </div>
    )
  }

  if (error || !account) {
    return (
      <div className="account-page">
        <Link className="tx-back" to="/account">← Back to accounts</Link>
        <div className="acct-alert" role="alert">{error || 'Account not found'}</div>
      </div>
    )
  }

  // Ownership guard: only the owner should see the ledger.
  if (account.user_id !== user.id) {
    return (
      <div className="account-page">
        <Link className="tx-back" to="/account">← Back to accounts</Link>
        <div className="acct-alert" role="alert">This account doesn't belong to you.</div>
      </div>
    )
  }

  // Newest first (they're stored oldest-first as they happen).
  const transactions = [...(account.transactions || [])].reverse()

  return (
    <div className="account-page">
      <Link className="tx-back" to="/account">← Back to accounts</Link>

      <div className={`tx-hero tx-hero--${account.account_type}`}>
        <span className="account-card__chip">{account.account_type}</span>
        <p className="account-card__label">Available balance</p>
        <p className="account-card__balance">${formatMoney(account.balance)}</p>
        <p className="account-card__number">
          •••• •••• •••• {String(account.account_id).padStart(4, '0')}
        </p>
      </div>

      <h2 className="tx-title">Transaction history</h2>

      {transactions.length === 0 ? (
        <div className="acct-empty">
          <div className="acct-empty__icon">🧾</div>
          <p className="acct-empty__title">No transactions yet</p>
          <p>Deposits and withdrawals will show up here.</p>
        </div>
      ) : (
        <ul className="tx-list">
          {transactions.map((t, i) => {
            const isDeposit = t.type === 'deposit'
            return (
              <li className="tx-row" key={i}>
                <span className={`tx-icon tx-icon--${isDeposit ? 'in' : 'out'}`}>
                  {isDeposit ? '↓' : '↑'}
                </span>
                <div className="tx-info">
                  <p className="tx-desc">
                    {t.description || (isDeposit ? 'Deposit' : 'Withdrawal')}
                  </p>
                  <p className="tx-type">{t.type}</p>
                </div>
                <span className={`tx-amount tx-amount--${isDeposit ? 'in' : 'out'}`}>
                  {isDeposit ? '+' : '−'}${formatMoney(t.amount)}
                </span>
              </li>
            )
          })}
        </ul>
      )}
    </div>
  )
}

export default AccountDetailPage
