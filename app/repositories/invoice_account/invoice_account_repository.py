from database.models.invoice_account.invoice_account_model import InvoiceAccountModel
from domain.invoice_account.invoice_account_entity import InvoiceAccountEntity
from sqlalchemy.orm import joinedload

class InvoiceAccountRepository:
    def __init__(self, db):
        self.db = db
        self.model = InvoiceAccountModel

    def create_invoice_account(self, entity: InvoiceAccountEntity):
        account = InvoiceAccountModel(balance=entity.balance, client_id=entity.client_id)
        self.db.add(account)
        self.db.commit()
        self.db.refresh(account)
        return account

    def get_invoice_account(self, account_id: int):
        return self.db.query(InvoiceAccountModel).filter(InvoiceAccountModel.id == account_id).first()

    def update_invoice_account(self, account_id: int, data: dict):
        account = self.get_invoice_account(account_id)
        if not account:
            return None
        for key, value in data.items():
            if hasattr(account, key) and value is not None:
                setattr(account, key, value)
        self.db.commit()
        self.db.refresh(account)
        return account

    def delete_invoice_account(self, account_id: int):
        account = self.get_invoice_account(account_id)
        if not account:
            return None
        self.db.delete(account)
        self.db.commit()
        return account

    def list_invoice_accounts(self):
        return self.db.query(InvoiceAccountModel).options(
            joinedload(InvoiceAccountModel.client),
            joinedload(InvoiceAccountModel.movements),
            joinedload(InvoiceAccountModel.bills)  # 🌟 NUEVO: Precarga las facturas cerradas en la misma query
        ).all()

    def get_invoice_account_by_client_id(self, client_id: int):
        return self.db.query(InvoiceAccountModel).filter(InvoiceAccountModel.client_id == client_id).first()

