from database.models.register.register_model import RegisterModel
from domain.register.register_entity import RegisterEntity

class RegisterRepository:
    def __init__(self, db):
        self.db = db
        self.model = RegisterModel

    def create_register(self, entity: RegisterEntity):
        register = RegisterModel(
            register_date=entity.register_date,
            shift=entity.shift,
            total_income=entity.total_income,
            total_outcome=entity.total_outcome,
            monthly_record_id=entity.monthly_record_id
        )
        self.db.add(register)
        self.db.commit()
        self.db.refresh(register)
        return register

    def get_register(self, register_id: int):
        return self.db.query(RegisterModel).filter_by(id=register_id).first()

    def list_registers(self):
        return self.db.query(RegisterModel).all()

    def delete_register(self, register_id: int):
        register = self.get_register(register_id)
        if not register:
            return None
        self.db.delete(register)
        self.db.commit()
        return register

    def adjust_register_balances(self, register_id: int, mov_type: str, amount_delta: float):
        """
        amount_delta: valor positivo para sumar, negativo para restar.
        """
        register = self.db.query(RegisterModel).filter_by(id=register_id).first()
        if not register:
            return None

        if mov_type == "INGRESO":
            register.total_income += amount_delta
            if register.monthly_record:
                register.monthly_record.total_income += amount_delta
        elif mov_type == "GASTO":
            register.total_outcome += amount_delta
            if register.monthly_record:
                register.monthly_record.total_outcome += amount_delta

        return register
