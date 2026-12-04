# domain/bill/bill_entity.py
class BillEntity:
    def __init__(self, invoice_account_id: int, date, balance: float, id: int = None):
        self.id = id
        self.invoice_account_id = invoice_account_id
        self.date = date
        self.balance = balance
