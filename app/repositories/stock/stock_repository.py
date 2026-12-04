from sqlalchemy.orm import joinedload

from database.models.product.product_model import ProductModel
from database.models.stock.stock_model import StockModel
from domain.stock.stock_entity import StockEntity

class StockRepository:
    def __init__(self, db):
        self.db = db
        self.model = StockModel

    def create_stock(self, entity: StockEntity):
        product = self.db.query(ProductModel).filter_by(id=entity.product_id).first()
        if not product:
            raise ValueError("Producto no encontrado")

        stock = StockModel(
            product_id=entity.product_id,
            stock_date=entity.stock_date
        )

        if product.format.value == "KILOS":
            stock.kilo_amount = entity.kilo_amount

        elif product.format.value == "UNITS":
            stock.unit_amount = entity.unit_amount

        elif product.format.value == "BUNDLE_KILOS":
            stock.bundle_amount = entity.bundle_amount
            stock.bundle_size = entity.bundle_size

        elif product.format.value == "BUNDLE_UNITS":
            stock.bundle_amount = entity.bundle_amount
            stock.bundle_unit = entity.bundle_unit

        self.db.add(stock)
        self.db.commit()
        self.db.refresh(stock)
        stock = (
            self.db.query(StockModel)
            .options(
                joinedload(StockModel.product)
            )
            .filter(StockModel.id == stock.id)
            .first()
        )

        return stock

    def get_stock(self, stock_id: int):
        return (
        self.db.query(StockModel)
        .options(
            joinedload(StockModel.product).joinedload(ProductModel.group),
            joinedload(StockModel.product).joinedload(ProductModel.suppliers)
        )
        .filter(StockModel.id == stock_id)
        .first()
    )

    def list_stock_by_product(self, product_id: int):
        return self.db.query(StockModel).filter_by(product_id=product_id).all()

    def list_stock_by_date(self, stock_date):
        return (
        self.db.query(StockModel)
        .options(
            joinedload(StockModel.product).joinedload(ProductModel.group),
            joinedload(StockModel.product).joinedload(ProductModel.suppliers)
        )
        .filter(StockModel.stock_date == stock_date)
        .all()
    )

    #Nuevo: actualizar stock existente
    def update_stock(self, stock_id: int, data: dict):
        stock = self.get_stock(stock_id)
        if not stock:
            return None
        # Actualizar solo los campos que vengan en data
        for key, value in data.items():
            if hasattr(stock, key):
                setattr(stock, key, value)
        self.db.commit()
        self.db.refresh(stock)
        return stock

    #Nuevo: eliminar stock existente
    def delete_stock(self, stock_id: int):
        stock = self.get_stock(stock_id)
        if not stock:
            return None
        self.db.delete(stock)
        self.db.commit()
        return True