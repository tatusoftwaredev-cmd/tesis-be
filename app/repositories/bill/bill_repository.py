# repositories/bill/bill_repository.py
from database.models.bill.bill_model import BillModel
from domain.bill.bill_entity import BillEntity

class BillRepository:
    def __init__(self, db):
        self.db = db

    def create_bill(self, entity: BillEntity):
        bill = BillModel(
            invoice_account_id=entity.invoice_account_id,
            date=entity.date,
            balance=entity.balance
        )
        self.db.add(bill)
        self.db.commit()
        self.db.refresh(bill)
        return bill

    def get_bills_by_account(self, invoice_account_id: int):
        return self.db.query(BillModel).filter_by(invoice_account_id=invoice_account_id).order_by(BillModel.date.desc()).all()
