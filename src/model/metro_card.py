class MetroCard:
    def __init__(self, card_number, balance):
        self.card_number = card_number
        self.balance = int(balance)

    def get_balance(self):
        return self.balance

    def add_balance(self, amount):
        self.balance += amount

    def deduct_balance(self, amount):
        if self.balance >= amount:
            self.balance -= amount
            return True
        return False
