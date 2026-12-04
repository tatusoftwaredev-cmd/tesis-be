from database.models.open_account.open_account_model import OpenAccountModel
from domain.open_account.open_account_entity import OpenAccountEntity
from sqlalchemy.orm import joinedload

class OpenAccountRepository:
    def __init__(self, db):
        self.db = db
        self.model = OpenAccountModel

    def create_open_account(self, entity: OpenAccountEntity):
        account = OpenAccountModel(balance=entity.balance, client_id=entity.client_id)
        self.db.add(account)
        self.db.commit()
        self.db.refresh(account)
        return account

    def get_open_account(self, account_id: int):
        return self.db.query(OpenAccountModel).filter(OpenAccountModel.id == account_id).first()

    def update_open_account(self, account_id: int, data: dict):
        account = self.get_open_account(account_id)
        if not account:
            return None
        for key, value in data.items():
            if hasattr(account, key) and value is not None:
                setattr(account, key, value)
        self.db.commit()
        self.db.refresh(account)
        return account

    def delete_open_account(self, account_id: int):
        account = self.get_open_account(account_id)
        if not account:
            return None
        self.db.delete(account)
        self.db.commit()
        return account

    def list_open_accounts(self):
        return self.db.query(OpenAccountModel).options(
            joinedload(OpenAccountModel.client),
            joinedload(OpenAccountModel.movements)
        ).all()

    def get_open_account_by_client_id(self, client_id: int):
        return self.db.query(OpenAccountModel).filter(OpenAccountModel.client_id == client_id).first()