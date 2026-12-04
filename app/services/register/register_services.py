from database.db_manager import get_db, SessionLocal
from database.models.register.register_model import RegisterModel

def create_register(data):
    with SessionLocal() as db:
        register = RegisterModel(
            register_date=data["register_date"],
            shift=data["shift"],
            balance=0.0,
            monthly_record_id=None  # inicialmente no asociado
        )
        db.add(register)
        db.commit()
        db.refresh(register)
    return {
        "id": register.id,
        "register_date": str(register.register_date),
        "shift": register.shift.value,
        "balance": register.balance
    }

def get_register(register_id):
    with SessionLocal() as db:
        register = db.query(RegisterModel).filter_by(id=register_id).first()
        if not register:
            return {"error": "Registro no encontrado"}
        return {
            "id": register.id,
            "register_date": str(register.register_date),
            "shift": register.shift.value,
            "total_income": register.total_income,
            "total_outcome": register.total_outcome,
            "monthly_record_id": register.monthly_record_id,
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
                for m in register.movements
            ]
        }
