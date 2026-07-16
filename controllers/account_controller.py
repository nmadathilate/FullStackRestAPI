from services.account_services import AccountService
from controllers.auth_dependency import get_current_user
from pydantic import BaseModel
from typing import Literal
from fastapi import APIRouter, HTTPException, Depends


accountService = AccountService()

router = APIRouter()

# Body for creating an account. Literal restricts type to checking/savings
# (anything else auto-returns a 422 before it reaches our code).
# Note: no user_id here — the owner comes from the auth token, not the client.
class AccountCreate(BaseModel):
    account_type: Literal["checking", "savings"]
    initial_balance: float = 0.0

# Body for deposit/withdraw actions. Just an amount — who is making the request
# is taken from the verified token, so the client can't claim to be someone else.
class AmountRequest(BaseModel):
    amount: float

# Create a new account for the logged-in user.
@router.post("/accounts")
def create_account(payload: AccountCreate, current_user: dict = Depends(get_current_user)):
    account = accountService.create_account(
        current_user["id"], payload.account_type, payload.initial_balance
    )
    if account is None:
        raise HTTPException(status_code=404, detail="User not found")
    return account

# List every account belonging to a user (may be empty).
# You can only list your OWN accounts, regardless of the id in the URL.
@router.get("/accounts/{user_id}")
def get_accounts(user_id: int, current_user: dict = Depends(get_current_user)):
    if user_id != current_user["id"]:
        raise HTTPException(status_code=403, detail="Cannot view another user's accounts")
    return accountService.get_accounts_by_user(user_id)

# Fetch a single account by its own account_id (must be yours).
@router.get("/accounts/detail/{account_id}")
def get_account(account_id: int, current_user: dict = Depends(get_current_user)):
    account = accountService.get_account(account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account["user_id"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="Account does not belong to this user")
    return account

# Delete an account by its account_id (must be yours).
@router.delete("/accounts/{account_id}")
def delete_account(account_id: int, current_user: dict = Depends(get_current_user)):
    account = accountService.get_account(account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    if account["user_id"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="Account does not belong to this user")
    accountService.delete_account(account_id)
    return {"message": "Account deleted successfully"}

@router.post("/accounts/deposit/{account_id}")
def deposit(account_id: int, payload: AmountRequest, current_user: dict = Depends(get_current_user)):
    try:
        account = accountService.deposit(account_id, current_user["id"], payload.amount)
        if account is None:
            raise HTTPException(status_code=404, detail="Account not found")
        return account
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/accounts/withdraw/{account_id}")
def withdraw(account_id: int, payload: AmountRequest, current_user: dict = Depends(get_current_user)):
    try:
        account = accountService.withdraw(account_id, current_user["id"], payload.amount)
        if account is None:
            raise HTTPException(status_code=404, detail="Account not found")
        return account
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))