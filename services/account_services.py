from repository.account_repository import AccountRepository
from repository.user_repository import UserRepository

class AccountService:
    def __init__(self):
        self.account_repository = AccountRepository()
        self.user_repository = UserRepository()  # used to verify the user exists

    # One account by its own account_id.
    def get_account(self, account_id):
        return self.account_repository.get_account(account_id)

    # All of a user's accounts.
    def get_accounts_by_user(self, user_id):
        return self.account_repository.get_accounts_by_user(user_id)

    def create_account(self, user_id, account_type, initial_balance=0.0):
        # The user must exist before we attach an account.
        if self.user_repository.get_user(user_id) is None:
            return None
        return self.account_repository.create_account(user_id, account_type, initial_balance)

    def update_account(self, account_id, updated_fields):
        return self.account_repository.update_account(account_id, updated_fields)

    def delete_account(self, account_id):
        return self.account_repository.delete_account(account_id)
    

    def deposit(self, account_id, user_id, amount, description="Deposit"):
        account = self.account_repository.get_account(account_id)
        if account is None:
            return None  # -> controller 404
        # Ownership gate: you can only deposit into an account you own.
        if account["user_id"] != user_id:
            raise PermissionError("Account does not belong to this user")  # -> controller 403
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        return self.account_repository.deposit(account_id, amount, description)
    
    def withdraw(self, account_id, user_id, amount, description="Withdrawal"):
        account = self.account_repository.get_account(account_id)
        if account is None:
            return None  # -> controller 404
        # Ownership gate: you can only withdraw from an account you own.
        if account["user_id"] != user_id:
            raise PermissionError("Account does not belong to this user")  # -> controller 403
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive")
        if account["balance"] < amount:
            raise ValueError("Insufficient funds for withdrawal")
        return self.account_repository.withdraw(account_id, amount, description)
