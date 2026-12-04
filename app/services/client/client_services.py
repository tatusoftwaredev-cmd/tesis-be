from repositories.client.client_repository import ClientRepository
from domain.client.client_entity import ClientEntity
from database.db_manager import get_db, SessionLocal

def create_client(data):
    with SessionLocal() as db:
        repo = ClientRepository(db)
        entity = ClientEntity(
            client_name=data.get("client_name"),
            phone_number=data.get("phone_number"),
            client_email=data.get("client_email"),
            client_code=data.get("client_code"),
            vat_status=data.get("vat_status")
        )
        client = repo.create_client(entity)
        return serialize_client(client)

def get_client(client_id):
    with SessionLocal() as db:
        repo = ClientRepository(db)
        client = repo.get_client_by_id(client_id)
        if not client:
            return {"error": "Cliente no encontrado"}
        return serialize_client(client)

def list_clients():
    with SessionLocal() as db:
        repo = ClientRepository(db)
        clients = repo.list_clients()
        return [serialize_client(c) for c in clients]

def update_client(client_id, data):
    with SessionLocal() as db:
        repo = ClientRepository(db)
        existing_client = repo.get_client_by_id(client_id)

        if not existing_client:
            raise LookupError(f"No se encontró el cliente con ID {client_id}.")

        merged_data = {
            "client_name": data.get("client_name", existing_client.client_name),
            "client_email": data.get("client_email", existing_client.client_email),
            "client_code": data.get("client_code", existing_client.client_code),
        }
        validate_unique_client_data(repo, merged_data, exclude_client_id=client_id)
        client = repo.update_client(client_id, merged_data)
        return serialize_client(client)

def delete_client(client_id):
    with SessionLocal() as db:
        repo = ClientRepository(db)
        client = repo.delete_client(client_id)
        if not client:
            return {"error": "Cliente no encontrado"}
        return {"message": f"Cliente {client_id} eliminado correctamente"}

def serialize_client(client):
    return {
        "id": client.id,
        "client_name": client.client_name,
        "phone_number": client.phone_number,
        "client_email": client.client_email,
        "client_code": client.client_code,
        "vat_status": client.vat_status.value if hasattr(client.vat_status, "value") else client.vat_status
    }

def validate_unique_client_data(client_repo, data: dict, exclude_client_id: int = None):
    client_name = (data.get("client_name") or "").strip()
    client_email = (data.get("client_email") or "").strip()
    client_code = (data.get("client_code") or "").strip()

    if not client_name:
        raise ValueError("El nombre o razón social del cliente es obligatorio.")

    if client_repo.get_by_name(client_name, exclude_id=exclude_client_id):
        raise ValueError(f"Ya existe un cliente registrado con el nombre '{client_name}'.")

    if client_email and client_repo.get_by_email(client_email, exclude_id=exclude_client_id):
        raise ValueError(f"El correo '{client_email}' ya está asociado a otro cliente.")

    if client_code and client_repo.get_by_code(client_code, exclude_id=exclude_client_id):
        raise ValueError(f"El CUIT / código '{client_code}' ya pertenece a otro cliente.")
