from repositories.client.client_repository import ClientRepository
from repositories.invoice_account.invoice_account_repository import InvoiceAccountRepository
from domain.client.client_entity import ClientEntity
from domain.invoice_account.invoice_account_entity import InvoiceAccountEntity
from database.db_manager import SessionLocal

def create_invoice_account(data):
    if not data:
        raise ValueError("No se recibieron datos para crear la cuenta.")

    with SessionLocal() as db:
        client_repo = ClientRepository(db)
        account_repo = InvoiceAccountRepository(db)

        # 1. Validar reglas de unicidad antes de tocar la BD
        validate_unique_client_data(client_repo, data)

        # Crear cliente
        client_entity = ClientEntity(
            client_name=data.get("client_name"),
            phone_number=data.get("phone_number"),
            client_email=data.get("client_email"),
            client_code=data.get("client_code"),
            vat_status=data.get("vat_status")
        )
        client = client_repo.create_client(client_entity)

        # Crear cuenta de facturación
        account_entity = InvoiceAccountEntity(
            balance=data.get("balance", 0.0),
            client_id=client.id
        )
        account = account_repo.create_invoice_account(account_entity)

        return {
            "id": account.id,                  # El ID en la raíz, igual que en el GET
            "balance": account.balance,
            "movements": [],                       # Lista vacía inicializada para evitar errores en .map()
            "bills": [],                           # Si es cuenta de facturación
            "client": {
                "id": client.id,
                "client_name": client.client_name,
                "client_code": client.client_code,
                "client_email": client.client_email,
                "phone_number": client.phone_number,
                "vat_status": client.vat_status.value if hasattr(client.vat_status, "value") else client.vat_statu
            }
        }

def get_invoice_account(client_id):
    with SessionLocal() as db:
        repo = InvoiceAccountRepository(db)
        account = repo.get_invoice_account(client_id)
        if not account:
            return {"error": "Cuenta de facturación no encontrada"}

        return {
            "id": account.id,
            "balance": account.balance,
            "client_id": account.client_id,
            # 🌟 NUEVO: Retorna las bills de la cuenta individual si se solicita por cliente
            "bills": [
                {
                    "id": b.id,
                    "date": str(b.date),
                    "balance": b.balance
                }
                for b in account.bills
            ]
        }

def update_invoice_account(client_id, data):
    if not data:
        raise ValueError("No se recibieron datos para actualizar el cliente.")
    with SessionLocal() as db:
        repo = InvoiceAccountRepository(db)
        client_repo = ClientRepository(db)

        # 1. Verificar que el cliente exista
        existing_client = client_repo.get_client_by_id(client_id)
        if not existing_client:
            raise LookupError(f"No se encontró el cliente con ID {client_id}.")

        account = repo.get_invoice_account_by_client_id(client_id)

        if not account:
            return LookupError("Cuenta de facturación no encontrada")

        merged_data = {
            "client_name": data.get("client_name", existing_client.client_name),
            "client_email": data.get("client_email", existing_client.client_email),
            "client_code": data.get("client_code", existing_client.client_code),
        }

        validate_unique_client_data(client_repo, merged_data, exclude_client_id=client_id)
        new_account = repo.update_invoice_account(client_id, data)
        return {"id": new_account.id, "balance": new_account.balance, "client_id": new_account.client_id}

def delete_invoice_account(client_id):
    with SessionLocal() as db:
        repo = InvoiceAccountRepository(db)
        account = repo.delete_invoice_account(client_id)
        if not account:
            return {"error": "Cuenta de facturación no encontrada"}
        return {"message": f"Cuenta de facturación del cliente {client_id} eliminada correctamente"}

def get_all_invoice_accounts():
    with SessionLocal() as db:
        repo = InvoiceAccountRepository(db)
        accounts = repo.list_invoice_accounts()
        return [
            {
                "id": a.id,
                "balance": a.balance,
                "client_id": a.client_id,
                "client": {
                    "id": a.client.id,
                    "client_name": a.client.client_name,
                    "client_email": a.client.client_email,
                    "phone_number": a.client.phone_number,
                    "client_code": a.client.client_code,
                    "vat_status": a.client.vat_status.value,
                },
                "movements": [
                    {
                        "id": m.id,
                        "type": m.type.value,
                        "movement_date": str(m.movement_date),
                        "amount": m.amount,
                        "value": m.value,
                        "description": m.description,
                        "number": m.number,
                    }
                    for m in a.movements
                ],
                # 🌟 NUEVO: Incluye el array de liquidaciones históricas para el Frontend
                "bills": [
                    {
                        "id": b.id,
                        "date": str(b.date),
                        "balance": b.balance
                    }
                    for b in a.bills
                ],
            }
            for a in accounts
        ]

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
