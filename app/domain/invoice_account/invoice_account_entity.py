class InvoiceAccountEntity:
    def __init__(self, balance: float, client_id: int = None, id: int = None):
        self.id = id
        self.balance = balance
        self.client_id = client_id
