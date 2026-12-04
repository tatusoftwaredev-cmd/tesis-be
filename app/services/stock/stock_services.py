from repositories.stock.stock_repository import StockRepository
from domain.stock.stock_entity import StockEntity
from database.db_manager import get_db, SessionLocal


def create_stock(data):
    with SessionLocal() as db:
        repo = StockRepository(db)
        entity = StockEntity(
            product_id=data["product_id"],
            stock_date=data["stock_date"],
            bundle_amount=data.get("bundle_amount", None),
            bundle_size=data.get("bundle_size", None),
            bundle_unit=data.get("bundle_unit", None),
            kilo_amount=data.get("kilo_amount", None),
            unit_amount=data.get("unit_amount", None)
        )
        stock = repo.create_stock(entity)
        return serialize_stock(stock)

def get_stock(stock_id):
    with SessionLocal() as db:
        repo = StockRepository(db)
        stock = repo.get_stock(stock_id)
        if not stock:
            return {"error": "Stock no encontrado"}
        return serialize_stock(stock)

def list_stock_by_product(product_id):
    with SessionLocal() as db:
        repo = StockRepository(db)
        stocks = repo.list_stock_by_product(product_id)
        return [serialize_stock(s) for s in stocks]

def list_stock_by_date(stock_date):
    with SessionLocal() as db:
        repo = StockRepository(db)
        stocks = repo.list_stock_by_date(stock_date)
        return [serialize_stock(s) for s in stocks]

def update_stock(stock_id, data):
    with SessionLocal() as db:
        repo = StockRepository(db)
        stock = repo.update_stock(stock_id, data)
        if not stock:
            return {"error": "Stock no encontrado"}
        return serialize_stock(stock)

def delete_stock(stock_id):
    with SessionLocal() as db:
        repo = StockRepository(db)
        deleted = repo.delete_stock(stock_id)
        if not deleted:
            return {"error": "Stock no encontrado"}
        return {"message": f"Stock con id {stock_id} eliminado correctamente"}

def serialize_stock(stock):
    product = stock.product
    data = {
        "id": stock.id,
        "stock_date": str(stock.stock_date),
        "format": product.format.value if product.format else None,
        "product": {
            "id": product.id,
            "code": product.code,
            "name": product.product_name,
            "group": {
                "id": product.group.id,
                "name": product.group.group_name
            } if product.group else None,
            "suppliers": [
                {
                    "id": s.id,
                    "name": s.supplier_name
                }
                for s in product.suppliers
            ]
        }
    }

    # Cantidad según formato
    if product.format.value == "KILOS":
        data["kilo_amount"] = stock.kilo_amount
    elif product.format.value == "UNITS":
        data["unit_amount"] = stock.unit_amount
    elif product.format.value == "BUNDLE_KILOS":
        data["bundle_amount"] = stock.bundle_amount
        data["bundle_size"] = stock.bundle_size
    elif product.format.value == "BUNDLE_UNITS":
        data["bundle_amount"] = stock.bundle_amount
        data["bundle_unit"] = stock.bundle_unit

    return data

