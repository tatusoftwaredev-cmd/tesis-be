from database.models.invoice_account.invoice_account_model import InvoiceAccountModel
from database.models.open_account.open_account_model import OpenAccountModel
from database.models.register.register_model import RegisterModel
from database.models.movement.movement_model import MovementModel
from repositories.movement.movement_repository import MovementRepository
from repositories.register.register_repository import RegisterRepository
from domain.movement.movement_entity import MovementEntity
from database.db_manager import get_db, SessionLocal


def create_movement(account_type, account_id, data):
    with SessionLocal() as db:
        repo = MovementRepository(db)
        entity = MovementEntity(
            type=data["type"],
            movement_date=data["movement_date"],
            amount=data["amount"],
            value=data["value"],  # 1 o -1
            description=data.get("description"),
            number=data.get("number"),
            open_account_id=account_id if account_type == "open" else None,
            invoice_account_id=account_id if account_type == "invoice" else None
        )
        # 1. Crear movimiento en la BD
        movement = repo.create_movement(entity)
        movements_list = []

        # 2. Actualizar balance de la cuenta correspondiente y recuperar su historial fresco
        if account_type == "open":
            account = db.query(OpenAccountModel).filter_by(id=account_id).first()
            if account:
                account.balance += movement.amount * movement.value
                db.commit()
                db.refresh(account)
                movements_list = repo.get_movements_by_open_account(account_id)
                # 3. Respuesta estructurada para el mapeo de React
                return {
                    "id": account_id,  # Importante: Enviamos el ID de la cuenta, NO del movimiento
                    "balance": account.balance if account else 0.0,
                    "movements": [
                        {
                            "id": m.id,
                            "type": m.type.value,
                            "movement_date": str(m.movement_date),
                            "amount": m.amount,
                            "value": m.value,
                            "description": m.description,
                            "number": m.number
                        }
                        for m in movements_list
                    ]
                }

        elif account_type == "invoice":
            account = db.query(InvoiceAccountModel).filter_by(id=account_id).first()
            if account:
                account.balance += movement.amount * movement.value
                db.commit()
                db.refresh(account)
                movements_list = repo.get_movements_by_invoice_account(account_id)

            # 3. Respuesta estructurada para el mapeo de React
            return {
                "id": account_id,  # Importante: Enviamos el ID de la cuenta, NO del movimiento
                "balance": account.balance if account else 0.0,
                "movements": [
                    {
                        "id": m.id,
                        "type": m.type.value,
                        "movement_date": str(m.movement_date),
                        "amount": m.amount,
                        "value": m.value,
                        "description": m.description,
                        "number": m.number
                    }
                    for m in movements_list
                ]
            }
        elif account_type == "register":
            # 1. Validar la existencia del registro de caja diario (turno)
            register = db.query(RegisterModel).filter_by(id=account_id).first()
            if not register:
                return {"error": "Registro diario / turno no encontrado"}

            # 2. Instanciar y guardar el movimiento en la base de datos
            # Asegúrate de asignar el campo 'register_id' en el modelo de movimientos
            new_mov = MovementEntity(
                amount=data.get("amount"),
                description=data.get("description"),
                movement_date=data.get("movement_date"),
                number="",
                type=data.get("type"),  # Ej: TICKET / PAGO
                value=data.get("value"),  # 1 o -1
                register_id=account_id  # Clave foránea vinculada al turno
            )
            db.add(new_mov)

            if entity.type == "INGRESO":
                register.total_income += entity.amount
                if register.monthly_record:
                    register.monthly_record.total_income += entity.amount
            elif entity.type == "GASTO":
                register.total_outcome += entity.amount
                if register.monthly_record:
                    register.monthly_record.total_outcome += entity.amount

            db.commit()

            # 3. Retornar la estructura espejo optimizada con la separación financiera
            movements_list = db.query(MovementModel).filter_by(register_id=account_id).order_by(
                MovementModel.id.desc()).all()
            return {
                "id": account_id,
                "total_income": register.total_income,
                "total_expenses": register.total_expenses,
                "net_balance": register.total_income - register.total_expenses,
                # Opcional calculado para facilitar el Front
                "register_date": str(register.register_date),
                "shift": register.shift.value if hasattr(register.shift, 'value') else str(register.shift),
                "monthly_record_id": register.monthly_record_id,
                "movements": [
                    {
                        "id": m.id,
                        "type": m.type.value if hasattr(m.type, 'value') else str(m.type),
                        "movement_date": str(m.movement_date),
                        "amount": m.amount,
                        "value": m.value,
                        "description": m.description,
                        "number": m.number
                    }
                    for m in movements_list
                ]
            }


# def list_movements(account_type, account_id):
#     with SessionLocal() as db:
#         repo = MovementRepository(db)
#         if account_type == "open":
#             account = db.query(OpenAccountModel).filter_by(id=account_id).first()
#             movements = repo.get_movements_by_open_account(account_id)
#         else:
#             account = db.query(InvoiceAccountModel).filter_by(client_id=client_id).first()
#             movements = repo.get_movements_by_invoice_account(client_id)
#     return {
#         "balance": account.balance if account else None,
#         "movements": [
#             {
#                 "id": m.id,
#                 "type": m.type.value,
#                 "movement_date": str(m.movement_date),
#                 "amount": m.amount,
#                 "value": m.value,
#                 "description": m.description,
#                 "number": m.number
#             }
#             for m in movements
#         ]
#     }

def delete_movement(movement_id: int):
    with SessionLocal() as db:
        mov_repo = MovementRepository(db)
        reg_repo = RegisterRepository(db)

        movement = mov_repo.get_movement_by_id(movement_id)
        if not movement:
            return {"error": "Movimiento no encontrado"}, 404

        # 1. Descontar el impacto en los balances del turno y del mes
        if movement.register_id:
            mov_type = movement.type.value if hasattr(movement.type, "value") else str(movement.type)
            reg_repo.adjust_register_balances(movement.register_id, mov_type, -float(movement.amount))

        # 2. Borrar el movimiento y guardar toda la transacción
        mov_repo.delete_movement(movement_id)
        db.commit()

        return {"message": f"Movimiento {movement_id} eliminado correctamente"}, 200


def update_movement_for_register(movement_id: int, data: dict):
    with SessionLocal() as db:
        mov_repo = MovementRepository(db)
        reg_repo = RegisterRepository(db)

        movement = mov_repo.get_movement_by_id(movement_id)
        if not movement:
            return {"error": "Movimiento no encontrado"}, 404

        old_type = movement.type.value if hasattr(movement.type, "value") else str(movement.type)
        old_amount = float(movement.amount)

        new_type = data.get("type", old_type)
        new_amount = float(data["amount"]) if "amount" in data else old_amount

        # 1. Recalcular balances en dos fases (restar viejo, sumar nuevo)
        if movement.register_id:
            reg_repo.adjust_register_balances(movement.register_id, old_type, -old_amount)
            reg_repo.adjust_register_balances(movement.register_id, new_type, new_amount)

        # 2. Actualizar los campos del movimiento y confirmar
        updated_fields = {
            "type": new_type,
            "amount": new_amount,
            "value": 1 if new_type == "INGRESO" else -1,
        }
        if "description" in data:
            updated_fields["description"] = data["description"]

        updated_mov = mov_repo.update_movement(movement_id, updated_fields)
        db.commit()
        db.refresh(updated_mov)

        return {
            "id": updated_mov.id,
            "type": updated_mov.type.value if hasattr(updated_mov.type, "value") else str(updated_mov.type),
            "movement_date": str(updated_mov.movement_date),
            "amount": updated_mov.amount,
            "value": updated_mov.value,
            "description": updated_mov.description,
            "number": updated_mov.number
        }, 200

def create_movement_for_register(register_id, data):
    with SessionLocal() as db:
        repo = MovementRepository(db)

        entity = MovementEntity(
            type=data["type"],
            movement_date=data["movement_date"],
            amount=data["amount"],
            value=data["value"],
            description=data.get("description"),
            number=data.get("number"),
            register_id=register_id
        )
        movement = repo.create_movement(entity)
        print(entity)
        register = db.query(RegisterModel).filter_by(id=register_id).first()
        if register:
            if entity.type == "INGRESO":
                register.total_income += entity.amount
                if register.monthly_record:
                    register.monthly_record.total_income += entity.amount
            elif entity.type == "GASTO":
                register.total_outcome += entity.amount
                if register.monthly_record:
                    register.monthly_record.total_outcome += entity.amount
            db.commit()
            db.refresh(register)
        return {
            "id": movement.id,
            "type": movement.type.value,
            "movement_date": str(movement.movement_date),
            "amount": movement.amount,
            "value": movement.value,
            "description": movement.description,
            "number": movement.number,
            "register_income": register.total_income,
            "register_outcome": register.total_outcome
        }

