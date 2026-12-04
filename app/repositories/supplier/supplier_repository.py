from database.models.supplier.supplier_model import SupplierModel
from domain.supplier.supplier_entity import SupplierEntity

class SupplierRepository:
    def __init__(self, db):
        self.db = db
        self.model = SupplierModel

    def create_supplier(self, entity: SupplierEntity):
        supplier = SupplierModel(
            supplier_name=entity.supplier_name,
            supplier_email=entity.supplier_email,
            phone_number=entity.phone_number
        )
        self.db.add(supplier)
        self.db.commit()
        self.db.refresh(supplier)
        return supplier

    def get_supplier(self, supplier_id: int):
        return self.db.query(SupplierModel).filter_by(id=supplier_id).first()

    def list_suppliers(self):
        return self.db.query(SupplierModel).all()

    def add_product_to_supplier(self, supplier_id: int, product):
        supplier = self.get_supplier(supplier_id)
        if not supplier:
            return None
        supplier.products.append(product)
        self.db.commit()
        self.db.refresh(supplier)
        return supplier

    def update_supplier(self, supplier_id: int, data: dict):
        supplier = self.get_supplier(supplier_id)
        if not supplier:
            return None

        # Actualizar solo los campos presentes en el dict
        for key, value in data.items():
            if hasattr(supplier, key) and value is not None:
                setattr(supplier, key, value)

        self.db.commit()
        self.db.refresh(supplier)
        return supplier

    def delete_supplier(self, supplier_id: int):
        supplier = self.get_supplier(supplier_id)
        if not supplier:
            return None
        self.db.delete(supplier)
        self.db.commit()
        return True

    def remove_product_from_supplier(self, supplier_id: int, product):
        supplier = self.get_supplier(supplier_id)
        if not supplier:
            return None
        if product in supplier.products:
            supplier.products.remove(product)
            self.db.commit()
            self.db.refresh(supplier)
        return supplier
