import datetime

#Account class shows encapsulation. Keeps balance and transactions private.
#Can only be accessed and modified by it's own methods
class Account:
    def __init__(self, user, balance = 0):
        self.user = user
        if balance < 0:
            raise ValueError("Starting balance cannot be negative")
        self.__balance = balance
        self.__transactions = []
        #Records the transaction if deposit is made with account creation
        if balance > 0:
            self.__transactions.append(("deposit", balance, datetime.datetime.now()))

    #Getter allows us to read __balance since it is a private variable
    @property
    def getBalance(self):
        return self.__balance

    #Adds money in the account making sure it is positive
    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Must deposit a positive amount")
        self.__balance += amount
        self.__transactions.append(("deposit", amount, datetime.datetime.now()))

    #Removes money from the account.
    #Guardrails to make sure the amount withdrawn is valid
    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Must withdraw a positive amount")
        if amount >= self.__balance:
            raise ValueError("Can't withdraw an amount greater than balance")
        self.__balance -= amount
        self.__transactions.append(("withdraw", amount, datetime.datetime.now()))

    #Returns a copy of transactions list so users can't modify it
    def history(self):
        return list(self.__transactions)