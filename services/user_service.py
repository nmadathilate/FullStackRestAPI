from repository.user_repository import UserRepository
import bcrypt

#userService that uses user repository
class UserService:
    def __init__(self):
        self.user_repository = UserRepository()

    def get_all_users(self):
        return self.user_repository.get_all_users()
    
    def get_user_by_username(self, username):
        return self.user_repository.get_user_by_username(username)
    
    def get_user_by_id(self, user_id):
        return self.user_repository.get_user(user_id)
    
    def create_user(self, user):
        # Hash the password before storing it
        if 'password' in user:
            hashed_password = bcrypt.hashpw(user['password'].encode('utf-8'), bcrypt.gensalt())
            user['password'] = hashed_password
        return self.user_repository.create_user(user)
    
    def update_user(self, user_id, updated_fields):
        # If the password is being updated, hash it before storing
        if 'password' in updated_fields:
            hashed_password = bcrypt.hashpw(updated_fields['password'].encode('utf-8'), bcrypt.gensalt())
            updated_fields['password'] = hashed_password
        return self.user_repository.update_user(user_id, updated_fields)
    
    def delete_user(self, user_id):
        return self.user_repository.delete_user(user_id)