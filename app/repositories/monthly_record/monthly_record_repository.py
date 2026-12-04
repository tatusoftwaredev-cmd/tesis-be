from database.models.monthly_record.monthly_record_model import MonthlyRecordModel
from domain.monthly_record.monthly_record_entity import MonthlyRecordEntity
from sqlalchemy import extract

class MonthlyRecordRepository:
    def __init__(self, db):
        self.db = db
        self.model = MonthlyRecordModel

    def create_monthly_record(self, entity: MonthlyRecordEntity):
        monthly = MonthlyRecordModel(date=entity.date, total_income=entity.total_income, total_outcome=entity.total_outcome)
        self.db.add(monthly)
        self.db.commit()
        self.db.refresh(monthly)
        return monthly

    def get_monthly_record(self, monthly_id: int):
        return self.db.query(MonthlyRecordModel).filter_by(id=monthly_id).first()

    def list_monthly_records(self):
        return self.db.query(MonthlyRecordModel).all()

    def delete_monthly_record(self, monthly_id: int):
        monthly = self.get_monthly_record(monthly_id)
        if not monthly:
            return None
        self.db.delete(monthly)
        self.db.commit()
        return monthly


    def get_monthly_record_by_date(self, year: int, month: int):
        return (
            self.db.query(MonthlyRecordModel)
            .filter(
                extract("year", MonthlyRecordModel.date) == year,
                extract("month", MonthlyRecordModel.date) == month
            )
            .first()
        )