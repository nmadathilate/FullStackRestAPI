from models.account import Account
from models.user import signup, login
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from controllers.user_controller import router as user_router
from controllers.account_controller import router as account_router

app = FastAPI()
app.include_router(user_router)
app.include_router(account_router)
app.add_middleware(
        CORSMiddleware,
        # Vite's dev server uses 5173, but falls back to 5174/5175 if the port
        # is taken. Allow the common dev ports so a fallback doesn't break CORS.
        allow_origins=[
            "http://localhost:5173",
            "http://localhost:5174",
            "http://localhost:5175",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"])

"""
Cli functions for a logged-in user's own account.
These do not modify the Account class data directly
"""

#Shows the logged-in user's own account details
def view_account(user, account):
    print(f"\nOwner:  {user.firstName} {user.lastName}")
    print(f"Balance:  ${account.getBalance}")

#Deposits into the logged-in user's own account
def deposit(account):
    try:
        amount = float(input("How much are you depositing "))
        account.deposit(amount)
        print(f"Deposited ${amount}. New balance: ${account.getBalance}")
    except ValueError as e:
        print(f"Error: {e}")

#Withdraws from the logged-in user's own account
def withdraw(account):
    try:
        amount = float(input("How much are you withdrawing "))
        account.withdraw(amount)
        print(f"Withdrew ${amount:.2f}. New balance: ${account.getBalance}")
    except ValueError as e:
        print(f"Error: {e}")

#Shows the logged-in user's own transaction history
def view_history(account):
    transactions = account.history()
    if not transactions:
        print("No transactions yet")
        return
    print("\nTransaction History:")
    for trans, amount, timestamp in transactions:
        when = timestamp.strftime("%Y-%m-%d %H:%M:%S")
        print(f"{when}    {trans.capitalize()}: ${amount:.2f}")

"""
Cli functions for signing up / logging in.
"""

#Runs signup, then creates the new user's account with an optional starting deposit
def handle_signup(users, accounts):
    user = signup(users)
    if user is None:
        return None

    try:
        raw = input("Starting deposit (blank for $0): ").strip()
        startingAmount = float(raw) if raw else 0
        accounts[user.username] = Account(user, startingAmount)
    except ValueError as e:
        print(f"Error: {e}")
        del users[user.username]
        return None

    return user

#Runs login and hands back the matching account
def handle_login(users, accounts):
    user = login(users)
    if user is None:
        return None, None
    return user, accounts[user.username]

#Menu shown before a user is logged in
def auth_menu(users, accounts):
    while True:
        print("\n--- Welcome ---")
        print("    1) Log In")
        print("    2) Sign Up")
        print("    3) Quit")
        choice = input("> ").strip()

        if choice == "1":
            user, account = handle_login(users, accounts)
            if user:
                return user, account
        elif choice == "2":
            user = handle_signup(users, accounts)
            if user:
                return user, accounts[user.username]
        elif choice == "3":
            return None, None
        else:
            print("Invalid choice")

#Menu shown once a user is logged in; scoped to their own account only
def session_menu(user, account):
    menu = {
        "1": ("View Account Details",     lambda: view_account(user, account)),
        "2": ("Deposit",                  lambda: deposit(account)),
        "3": ("Withdraw",                 lambda: withdraw(account)),
        "4": ("View Transaction History", lambda: view_history(account)),
        "5": ("Log Out",                  None),
    }

    while True:
        print(f"\n--- Banking Menu ({user.username}) ---")
        for key, (label, _) in menu.items():
            print(f"    {key}) {label}")
        choice = input("> ").strip()

        if choice == "5":
            print("Logging out...")
            return
        elif choice in menu:
            menu[choice][1]()
        else:
            print("Invalid choice")

def main():
    
    '''
    users = {}       #Stores all registered users, keyed by username
    accounts = {}    #Stores each user's account, keyed by username

    while True:
        user, account = auth_menu(users, accounts)
        if user is None:
            print("Quitting....")
            break
        session_menu(user, account)

'''
if __name__ == "__main__":
    main()