from sqlalchemy.orm import joinedload
from database.models.order.order_model import OrderModel, OrderStatus

class OrderRepository:
    def __init__(self, db):
        self.db = db

    def get_all_orders(self):
        return (
            self.db.query(OrderModel)
            .options(joinedload(OrderModel.product), joinedload(OrderModel.supplier))
            .order_by(OrderModel.order_date.desc(), OrderModel.id.desc())
            .all()
        )

    def get_order_by_id(self, order_id: int):
        return (
            self.db.query(OrderModel)
            .options(joinedload(OrderModel.product), joinedload(OrderModel.supplier))
            .filter_by(id=order_id)
            .first()
        )

    def get_orders_by_status(self, status: OrderStatus):
        return (
            self.db.query(OrderModel)
            .options(joinedload(OrderModel.product), joinedload(OrderModel.supplier))
            .filter_by(status=status)
            .order_by(OrderModel.order_date.desc())
            .all()
        )

    def create_order(self, order_data: dict):
        new_order = OrderModel(**order_data)
        self.db.add(new_order)
        self.db.commit()
        self.db.refresh(new_order)
        return self.get_order_by_id(new_order.id)

    def update_order(self, order_id: int, updated_fields: dict):
        order = self.get_order_by_id(order_id)
        if not order:
            return None

        for key, value in updated_fields.items():
            setattr(order, key, value)

        self.db.commit()
        self.db.refresh(order)
        return order

    def delete_order(self, order_id: int):
        order = self.get_order_by_id(order_id)
        if not order:
            return None

        self.db.delete(order)
        self.db.commit()
        return order
