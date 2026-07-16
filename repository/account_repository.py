import os
from dotenv import load_dotenv
from pymongo import MongoClient, ReturnDocument
load_dotenv()  # Load environment variables from .env file
uri = os.getenv("MONGODB_URI")
db_name = os.getenv("MONGODB_DB")

class AccountRepository:
    def __init__(self):
        client = MongoClient(uri)
        self.collection = client[db_name]["accounts"]

    # A single account, looked up by its OWN account_id.
    def get_account(self, account_id):
        return self.collection.find_one({"account_id": account_id}, {"_id": 0})

    # Every account that belongs to one user (checking, savings, ...).
    def get_accounts_by_user(self, user_id):
        return list(self.collection.find({"user_id": user_id}, {"_id": 0}))

    def create_account(self, user_id, account_type, initial_balance=0.0):
        account = {
            "account_id": self._next_account_id(),  # the account's own unique id
            "user_id": user_id,                      # the link back to the owner
            "account_type": account_type,            # "checking" or "savings"
            "balance": initial_balance,
            "transactions": [],
        }
        self.collection.insert_one(account)
        if initial_balance > 0:
            # Record the initial deposit as a transaction.
            account["transactions"].append({
                "type": "deposit",
                "amount": initial_balance,
                "description": "Initial deposit",
            })
            self.collection.update_one(
                {"account_id": account["account_id"]},
                {"$set": {"transactions": account["transactions"]}}
            )
        account.pop("_id", None)  # Remove the MongoDB ObjectId for clean JSON response
        return account

    # Update one account by its account_id; returns the updated doc (or None if no match).
    def update_account(self, account_id, updated_fields):
        return self.collection.find_one_and_update(
            {"account_id": account_id},
            {"$set": updated_fields},
            projection={"_id": 0},
            return_document=ReturnDocument.AFTER,
        )

    def delete_account(self, account_id):
        result = self.collection.delete_one({"account_id": account_id})
        return result.deleted_count > 0

    def _next_account_id(self):
        last_account = self.collection.find_one(
            sort=[("account_id", -1)],
            projection={"account_id": 1, "_id": 0}
        )
        return (last_account["account_id"] + 1) if last_account else 1
    
    # Atomic deposit: $inc bumps the balance and $push appends the transaction
    # in one server-side operation (no read-modify-write, safe under concurrency).
    # Returns the updated account, or None if no account matched.
    def deposit(self, account_id, amount, description="Deposit"):
        transaction = {"type": "deposit", "amount": amount, "description": description}
        return self.collection.find_one_and_update(
            {"account_id": account_id},
            {"$inc": {"balance": amount}, "$push": {"transactions": transaction}},
            projection={"_id": 0},
            return_document=ReturnDocument.AFTER,
        )

    # Atomic withdraw: same idea, $inc by a negative amount.
    def withdraw(self, account_id, amount, description="Withdrawal"):
        transaction = {"type": "withdrawal", "amount": amount, "description": description}
        return self.collection.find_one_and_update(
            {"account_id": account_id},
            {"$inc": {"balance": -amount}, "$push": {"transactions": transaction}},
            projection={"_id": 0},
            return_document=ReturnDocument.AFTER,
        )
    