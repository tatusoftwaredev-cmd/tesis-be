from database.models.movement.movement_model import MovementModel, MovementType
from domain.movement.movement_entity import MovementEntity

class MovementRepository:
    def __init__(self, db):
        self.db = db
        self.model = MovementModel

    def create_movement(self, entity: MovementEntity):
        movement = MovementModel(
            type=MovementType[entity.type],
            movement_date=entity.movement_date,
            amount=entity.amount,
            value=entity.value,
            description=entity.description,
            number=entity.number,
            open_account_id=entity.open_account_id,
            invoice_account_id=entity.invoice_account_id,
            register_id = entity.register_id
        )
        self.db.add(movement)
        self.db.commit()
        self.db.refresh(movement)
        return movement

    def get_movements_by_open_account(self, open_account_id: int):
        return self.db.query(MovementModel).filter_by(open_account_id=open_account_id).all()

    def get_movements_by_invoice_account(self, invoice_account_id: int):
        return self.db.query(MovementModel).filter_by(invoice_account_id=invoice_account_id).all()

    def get_movement_by_id(self, movement_id: int):
        return self.db.query(MovementModel).filter(MovementModel.id == movement_id).first()

    def update_movement(self, movement_id: int, updated_fields: dict):
        movement = self.get_movement_by_id(movement_id)
        if not movement:
            return None

        for key, value in updated_fields.items():
            setattr(movement, key, value)
        return movement

    def delete_movement(self, movement_id: int):
        movement = self.get_movement_by_id(movement_id)
        if not movement:
            return None
        self.db.delete(movement)
        return movement