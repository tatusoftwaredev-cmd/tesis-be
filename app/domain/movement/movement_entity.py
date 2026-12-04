class MovementEntity:
    def __init__(self, type: str, movement_date, amount: float, value: int, description: str, number: str,
                 open_account_id: int = None, invoice_account_id: int = None, id: int = None, register_id: int = None):
        self.id = id
        self.type = type
        self.movement_date = movement_date
        self.amount = amount
        self.value = value
        self.description = description
        self.number = number
        self.open_account_id = open_account_id
        self.invoice_account_id = invoice_account_id
        self.register_id = register_id
