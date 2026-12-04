from database.db_manager import SessionLocal
from database.models.movement.movement_model import MovementModel
from repositories.monthly_record.monthly_record_repository import MonthlyRecordRepository
from repositories.register.register_repository import RegisterRepository
from domain.monthly_record.monthly_record_entity import MonthlyRecordEntity
from domain.register.register_entity import RegisterEntity
from database.models.monthly_record.monthly_record_model import MonthlyRecordModel
from database.models.register.register_model import RegisterModel, ShiftType
from sqlalchemy.orm import joinedload
from datetime import datetime


# --- SERVICIOS DE REGISTRO MENSUAL ---

def create_monthly_record_service(data):  # 🌟 Ahora recibe data para capturar la fecha
    with SessionLocal() as db:
        repo = MonthlyRecordRepository(db)

        # Validar y transformar la fecha del string HTML5
        date_str = data.get("date")
        try:
            record_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            return {"error": "Formato de fecha inválido. Debe ser YYYY-MM-DD"}, 400

        entity = MonthlyRecordEntity(date=record_date)
        new_record = repo.create_monthly_record(entity)
        return {
            "id": new_record.id,
            "date": str(new_record.date),  # 🌟 Retorna la fecha al Front
            "total_income": new_record.total_income,
            "total_outcome": new_record.total_outcome,
            "registers": []
        }, 201


def get_all_monthly_records_service():
    with SessionLocal() as db:
        # Se mantiene la query optimizada con ordenamiento por fecha desde el repositorio
        records = db.query(MonthlyRecordModel).options(
            joinedload(MonthlyRecordModel.registers).joinedload(RegisterModel.movements)
        ).order_by(MonthlyRecordModel.date.desc()).all()

        return[
            {
                "id": m.id,
                "date": str(m.date),
                "total_income": m.total_income,
                "total_outcome": m.total_outcome,
                "registers": [
                    {
                        "id": r.id,
                        "register_date": str(r.register_date),
                        "shift": r.shift.value,
                        "total_income": r.total_income,
                        "total_outcome": r.total_outcome,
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
                            for m in r.movements
                        ]
                    } for r in m.registers
                ]
            }
        for m in records
        ], 200


# --- SERVICIOS DE REGISTROS DIARIOS / TURNOS (REGISTERS) ---

def create_register_service(data):
    with SessionLocal() as db:
        repo = RegisterRepository(db)

        # Validar y convertir la fecha desde el string HTML5 (YYYY-MM-DD)
        date_str = data.get("register_date")
        try:
            register_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except (ValueError, TypeError):
            return {"error": "Formato de fecha inválido. Debe ser YYYY-MM-DD"}, 400

        # Validar que el turno enviado pertenezca al Enum ShiftType
        shift_str = data.get("shift")
        if shift_str not in [e.value for e in ShiftType]:
            return {"error": f"Turno inválido. Opciones válidas: {[e.value for e in ShiftType]}"}, 400

        entity = RegisterEntity(
            register_date=register_date,
            shift=ShiftType(shift_str),
            monthly_record_id=data.get("monthly_record_id"),  # Puede ser None (nullable)
            total_income=data.get("total_income"),
            total_outcome=data.get("total_outcome")
        )

        new_register = repo.create_register(entity)
        return {
            "id": new_register.id,
            "register_date": str(new_register.register_date),
            "shift": new_register.shift.value,
            "monthly_record_id": new_register.monthly_record_id,
            "total_income": new_register.total_income,
            "total_outcome": new_register.total_outcome,
            "movements": []
        }, 201

def search_monthly_record_by_date(date: str):
    try:
        year_str, month_str = date.split("-")
        year, month = int(year_str), int(month_str)
    except ValueError:
        return {"error": "Formato inválido. Use YYYY-MM"}, 400

    with SessionLocal() as db:
        repo = MonthlyRecordRepository(db)
        record = repo.get_monthly_record_by_date(year, month)

        if not record:
            return [], 200

        # Serializa el registro igual que en tu método list_monthly_records
        return [{
                "id": record.id,
                "date": str(record.date),
                "total_income": record.total_income,
                "total_outcome": record.total_outcome,
                "registers": [
                    {
                        "id": r.id,
                        "register_date": str(r.register_date),
                        "shift": r.shift.value,
                        "total_income": r.total_income,
                        "total_outcome": r.total_outcome,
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
                            for m in r.movements
                        ]
                    } for r in record.registers
                ]
            }], 200

def delete_monthly_record_service(monthly_id: int):
    with SessionLocal() as db:
        monthly = db.query(MonthlyRecordModel).filter_by(id=monthly_id).first()
        if not monthly:
            return {"error": "Registro mensual no encontrado"}, 404

        # Eliminar movimientos y turnos asociados para evitar errores de integridad
        for reg in monthly.registers:
            db.query(MovementModel).filter_by(register_id=reg.id).delete()
            db.delete(reg)

        db.delete(monthly)
        db.commit()
        return {"message": f"Registro mensual {monthly_id} eliminado correctamente"}, 200


def delete_register_service(register_id: int):
    with SessionLocal() as db:
        register = db.query(RegisterModel).filter_by(id=register_id).first()
        if not register:
            return {"error": "Registro de turno no encontrado"}, 404

        # Descontar totales del período mensual padre si está asociado
        if register.monthly_record:
            register.monthly_record.total_income = max(
                0.0, (register.monthly_record.total_income or 0.0) - (register.total_income or 0.0)
            )
            register.monthly_record.total_outcome = max(
                0.0, (register.monthly_record.total_outcome or 0.0) - (register.total_outcome or 0.0)
            )

        # Eliminar movimientos del turno
        db.query(MovementModel).filter_by(register_id=register_id).delete()
        db.delete(register)
        db.commit()
        return {"message": f"Registro de turno {register_id} eliminado correctamente"}, 200

