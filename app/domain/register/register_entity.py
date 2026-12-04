class RegisterEntity:
    def __init__(self, register_date, shift: str, monthly_record_id: int, total_income: float = 0.0,
                 total_outcome: float = 0.0, id: int = None):
        self.id = id
        self.register_date = register_date
        self.shift = shift
        self.monthly_record_id = monthly_record_id
        self.total_income = total_income
        self.total_outcome = total_outcome
