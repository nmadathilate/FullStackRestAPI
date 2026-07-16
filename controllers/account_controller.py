from services.account_services import AccountService
from pydantic import BaseModel
from typing import Literal
from fastapi import APIRouter, HTTPException


accountService = AccountService()

router = APIRouter()

# Body for creating an account. Literal restricts type to checking/savings
# (anything else auto-returns a 422 before it reaches our code).
class AccountCreate(BaseModel):
    user_id: int
    account_type: Literal["checking", "savings"]
    initial_balance: float = 0.0

# Body for deposit/withdraw actions.
# user_id = who is making the request. In a real app this would come from an
# auth token, not the client. It's here as a stand-in so we can enforce ownership.
class AmountRequest(BaseModel):
    user_id: int
    amount: float

# Create a new account for a user.
@router.post("/accounts")
def create_account(payload: AccountCreate):
    account = accountService.create_account(
        payload.user_id, payload.account_type, payload.initial_balance
    )
    if account is None:
        raise HTTPException(status_code=404, detail="User not found")
    return account

# List every account belonging to a user (may be empty).
@router.get("/accounts/{user_id}")
def get_accounts(user_id: int):
    return accountService.get_accounts_by_user(user_id)

# Fetch a single account by its own account_id.
@router.get("/accounts/detail/{account_id}")
def get_account(account_id: int):
    account = accountService.get_account(account_id)
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    return account

# Delete an account by its account_id.
@router.delete("/accounts/{account_id}")
def delete_account(account_id: int):
    if not accountService.delete_account(account_id):
        raise HTTPException(status_code=404, detail="Account not found")
    return {"message": "Account deleted successfully"}

@router.post("/accounts/deposit/{account_id}")
def deposit(account_id: int, payload: AmountRequest):
    try:
        account = accountService.deposit(account_id, payload.user_id, payload.amount)
        if account is None:
            raise HTTPException(status_code=404, detail="Account not found")
        return account
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/accounts/withdraw/{account_id}")
def withdraw(account_id: int, payload: AmountRequest):
    try:
        account = accountService.withdraw(account_id, payload.user_id, payload.amount)
        if account is None:
            raise HTTPException(status_code=404, detail="Account not found")
        return account
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) 