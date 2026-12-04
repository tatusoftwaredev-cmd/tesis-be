from sqlalchemy.orm import joinedload
from database.models.product.product_model import ProductModel, ProductFormat
from domain.product.product_entity import ProductEntity

class ProductRepository:
    def __init__(self, db):
        self.db = db
        self.model = ProductModel

    def create_product(self, entity: ProductEntity):
        product = ProductModel(
            product_name=entity.product_name,
            format=ProductFormat[entity.format],  # Convertir string a Enum
            code=entity.code,
            group_id=entity.group_id
        )
        self.db.add(product)
        self.db.commit()
        self.db.refresh(product)

        product = (
            self.db.query(ProductModel)
            .options(
                joinedload(ProductModel.group),
                joinedload(ProductModel.suppliers)
            )
            .filter(ProductModel.id == product.id)
            .first()
        )
        return product

    def get_product(self, product_id: int):
        return (
            self.db.query(ProductModel)
            .options(
                joinedload(ProductModel.group),  # carga relación con Group
                joinedload(ProductModel.suppliers)  # carga relación con Supplier
            )
            .filter_by(id=product_id)
            .first()
        )

    def list_products(self):
        return (
            self.db.query(ProductModel)
            .options(
                joinedload(ProductModel.group),
                joinedload(ProductModel.suppliers)
            )
            .all()
        )

    def update_product(self, product_id: int, data: dict):
        product = self.get_product(product_id)
        if not product:
            return None
        for key, value in data.items():
            if hasattr(product, key) and value is not None:
                setattr(product, key, value)
        self.db.commit()
        self.db.refresh(product)

        product = (
            self.db.query(ProductModel)
            .options(
                joinedload(ProductModel.group),
                joinedload(ProductModel.suppliers)
            )
            .filter(ProductModel.id == product.id)
            .first()
        )
        return product

    def delete_product(self, product_id: int):
        product = self.get_product(product_id)
        if not product:
            return None
        self.db.delete(product)
        self.db.commit()
        return product
