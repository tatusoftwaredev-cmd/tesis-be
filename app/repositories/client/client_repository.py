from sqlalchemy import func
from database.models.client.client_model import ClientModel

class ClientRepository:
    def __init__(self, db):
        self.db = db

    def get_by_name(self, client_name: str, exclude_id: int = None):
        if not client_name:
            return None
        query = self.db.query(ClientModel).filter(
            func.lower(ClientModel.client_name) == client_name.strip().lower()
        )
        if exclude_id is not None:
            query = query.filter(ClientModel.id != exclude_id)
        return query.first()

    def get_by_email(self, client_email: str, exclude_id: int = None):
        if not client_email:
            return None
        query = self.db.query(ClientModel).filter(
            func.lower(ClientModel.client_email) == client_email.strip().lower()
        )
        if exclude_id is not None:
            query = query.filter(ClientModel.id != exclude_id)
        return query.first()

    def get_by_code(self, client_code: str, exclude_id: int = None):
        if not client_code:
            return None
        query = self.db.query(ClientModel).filter(
            func.lower(ClientModel.client_code) == client_code.strip().lower()
        )
        if exclude_id is not None:
            query = query.filter(ClientModel.id != exclude_id)
        return query.first()

    def create_client(self, entity, auto_commit: bool = True):
        client = ClientModel(
            client_name=entity.client_name.strip(),
            phone_number=entity.phone_number.strip() if entity.phone_number else None,
            client_email=entity.client_email.strip() if entity.client_email else None,
            client_code=entity.client_code.strip() if entity.client_code else None,
            vat_status=entity.vat_status
        )
        self.db.add(client)
        if auto_commit:
            self.db.commit()
            self.db.refresh(client)
        else:
            self.db.flush()  # Obtiene client.id sin cerrar la transacción
        return client

    def get_client_by_id(self, client_id: int):
        return self.db.query(ClientModel).filter(ClientModel.id == client_id).first()

    def list_clients(self):
        return self.db.query(ClientModel).all()

    def update_client(self, client_id: int, data: dict):
        client = self.db.query(ClientModel).filter(ClientModel.id == client_id).first()
        if not client:
            return None
        for key, value in data.items():
            if hasattr(client, key) and value is not None:
                if isinstance(value, str):
                    cleaned = value.strip()
                    # Si email o code vienen vacíos al editar, guardamos None para no romper UNIQUE
                    if key in ("client_email", "client_code", "phone_number") and cleaned == "":
                        cleaned = None
                    setattr(client, key, cleaned)
                else:
                    setattr(client, key, value)
        self.db.commit()
        self.db.refresh(client)
        return client

    def delete_client(self, client_id: int):
        client = self.db.query(ClientModel).filter(ClientModel.id == client_id).first()
        if not client:
            return None
        self.db.delete(client)
        self.db.commit()
        return client
