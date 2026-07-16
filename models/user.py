import bcrypt
from getpass import getpass

class User:
    def __init__(self, accountId, firstName, lastName, email, username, password):
        self.accountId = accountId
        self.firstName = firstName
        self.lastName = lastName
        self.__email = email
        self.username = username
        self.password = password

    @property
    def email(self):
        return self.__email

    @email.setter
    def email(self, email):
        self.__email = email

    @property
    def password(self):
        raise AttributeError("password is write-only")

    @password.setter
    def password(self, password):
        self.__password = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())

    def check_password(self, raw_password):
        if bcrypt.checkpw(raw_password.encode("utf-8"), self.__password):
            return True
        else:
            print("Invalid Password Please Try Again")
            return False

"""
Cli functions that deal with signup/login.
These do not modify the User class data directly
"""

#Checks that an email contains an "@" and a "."
def is_valid_email(email):
    return "@" in email and "." in email
   
#Prompts for new account details and creates a User if the username is free
def signup(users):
    username = input("Choose a username: ").strip()
    if username in users:
        print(f"Username '{username}' is already taken")
        return None

    firstName = input("First name: ").strip()
    lastName = input("Last name: ").strip()
    email = input("Email: ").strip()
    if not is_valid_email(email):
        print("Invalid email address")
        return None

    password = getpass("Choose a password: ")
    confirmPassword = getpass("Confirm password: ")
    if password != confirmPassword:
        print("Passwords do not match")
        return None

    accountId = len(users) + 1
    user = User(accountId, firstName, lastName, email, username, password)
    users[username] = user
    print(f"Account created for {username}")
    return user

#Prompts for credentials and returns the matching User if they're correct
def login(users):
    username = input("Username: ").strip()
    if username not in users:
        print("Invalid Password Please Try Again")
        return None

    password = getpass("Password: ")
    user = users[username]
    if user.check_password(password):
        print(f"Welcome back, {user.firstName}!")
        return user
    return None
