import os
from dotenv import load_dotenv
from pymongo import MongoClient, ReturnDocument

load_dotenv()  # Load environment variables from .env file
uri = os.getenv("MONGODB_URI")
db_name = os.getenv("MONGODB_DB")   

class UserRepository:
    def __init__(self):
        client = MongoClient(uri)
        self.collection = client[db_name]["users"]

        # Enforce unique usernames at the database level. A duplicate insert
        # then raises DuplicateKeyError, which the controller maps to a 409.
        self.collection.create_index("username", unique=True)

        # Seed the collection once so the demo has data on a fresh cluster.
        if self.collection.count_documents({}) == 0:
            self.collection.insert_many([
                {"id": 1, "username": "nick",  "first_name": "Nick",  "last_name": "Smith",       "email": "nick.smith@example.com"},
                {"id": 2, "username": "nevin", "first_name": "Nevin", "last_name": "Madathilate", "email": "nevin.madathilate@example.com"},
                {"id": 3, "username": "mynor", "first_name": "Mynor", "last_name": "Mendez",      "email": "mynor.mendez@example.com"},
            ])

    # Read all users from MongoDB. Exclude _id (ObjectId isn't JSON-serializable).
    def get_all_users(self):
        return list(self.collection.find({}, {"_id": 0}))
    
    
    def get_user(self, user_id):
        return self.collection.find_one({"id": user_id}, {"_id": 0})
    
    def get_user_by_username(self, username):
        return self.collection.find_one({"username": username}, {"_id": 0})

    def _next_id(self):
        last_user = self.collection.find_one(sort=[("id", -1)])
        return (last_user["id"] + 1) if last_user else 1

    def create_user(self, user):
        user["id"] = self._next_id()
        self.collection.insert_one(user)   # insert_one adds an _id to the dict in place
        user.pop("_id", None)              # drop it so the response is clean JSON
        return user
    
    # Update the matching user and return the updated document (or None if no match).
    def update_user(self, user_id, updated_fields):
        # Empty PATCH body: nothing to $set, so just return the current user.
        if not updated_fields:
            return self.collection.find_one({"id": user_id}, {"_id": 0})
        return self.collection.find_one_and_update(
            {"id": user_id},
            {"$set": updated_fields},
            projection={"_id": 0},                    # keep ObjectId out of the response
            return_document=ReturnDocument.AFTER,      # return the doc AFTER the update
        )
    
    def delete_user(self, user_id):
        result = self.collection.delete_one({"id": user_id})
        return result.deleted_count > 0
    