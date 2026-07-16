//Base URL comes from env file, falls back to localhost:8000
const BASE_URL=import.meta.env.VITE_API_URL || 'http://localhost:8000';


//helpers for jwt token storage in localStorage
const TOKEN_KEY = 'jwt_token';
export function getToken() {
    return localStorage.getItem(TOKEN_KEY);
}
export function setToken(token) {
    localStorage.setItem(TOKEN_KEY, token);
}
export function clearToken() {
    localStorage.removeItem(TOKEN_KEY);
}

//Function that talks to the backend API, 
// takes a path and options object, 
// returns a promise that resolves to the JSON response
async function request(path, options={}) {
    const token = getToken();
    const headers = {...options.headers};
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }
    const res = await fetch(`${BASE_URL}${path}`, { ...options, headers });
    if (!res.ok) {
        // FastAPI sends errors as { "detail": "..." }. Surface that message
        // if it's there; otherwise fall back to the status code.
        let message = `Request failed (${res.status})`;
        try {
            const data = await res.json();
            if (data && data.detail) message = data.detail;
        } catch {
            // response had no JSON body — keep the status message
        }
        throw new Error(message);
    }
    return res.json();
}

//methods components will read easily
export function getUsers() {
    return request('/users');
}

export function signUp(payload) {
    return request('/users', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
    });
}

export function loginUser(payload) {
    return request('/users/login', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
    });
}

// ---- Accounts ----

// All accounts belonging to one user.
export function getAccounts(userId) {
    return request(`/accounts/${userId}`);
}

// A single account (with its transactions) by its own account_id.
export function getAccount(accountId) {
    return request(`/accounts/detail/${accountId}`);
}

// Open a new account. payload: { user_id, account_type, initial_balance }
export function createAccount(payload) {
    return request('/accounts', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    });
}

// Deposit into an account. payload: { user_id, amount }. Returns updated account.
export function deposit(accountId, payload) {
    return request(`/accounts/deposit/${accountId}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    });
}

// Withdraw from an account. payload: { user_id, amount }. Returns updated account.
export function withdraw(accountId, payload) {
    return request(`/accounts/withdraw/${accountId}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    });
}

