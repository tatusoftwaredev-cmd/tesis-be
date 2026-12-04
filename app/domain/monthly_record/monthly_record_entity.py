from datetime import date

class MonthlyRecordEntity:
    def __init__(self, date: date, total_income: float = 0.0, total_outcome: float | int = 0.0, id: int = None):
        self.id = id
        self.date = date
        self.total_income = total_income
        self.total_outcome = total_outcome
