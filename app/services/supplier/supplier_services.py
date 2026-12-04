from domain.supplier.supplier_entity import SupplierEntity
from repositories.supplier.supplier_repository import SupplierRepository
from repositories.product.product_repository import ProductRepository
from database.db_manager import get_db

# Función auxiliar para serializar un supplier
def serialize_supplier(supplier):
    return {
        "id": supplier.id,
        "supplier_name": supplier.supplier_name,
        "supplier_email": supplier.supplier_email,
        "phone_number": supplier.phone_number,
        "products": [
            {
                "id": p.id,
                "product_name": p.product_name,
                "code": p.code,
                "format": p.format.value if hasattr(p.format, "value") else p.format
            }
            for p in supplier.products
        ]
    }

def create_supplier(data):
    db = next(get_db())
    repo = SupplierRepository(db)
    entity = SupplierEntity(
        supplier_name=data.get("supplier_name"),
        supplier_email=data.get("supplier_email"),
        phone_number=data.get("phone_number")
    )
    supplier = repo.create_supplier(entity)
    return serialize_supplier(supplier)

def update_supplier(supplier_id, data):
    db = next(get_db())
    repo = SupplierRepository(db)
    supplier = repo.update_supplier(supplier_id, data)
    if not supplier:
        return {"error": "Proveedor no encontrado"}
    return serialize_supplier(supplier)

def delete_supplier(supplier_id):
    db = next(get_db())
    repo = SupplierRepository(db)
    result = repo.delete_supplier(supplier_id)
    if not result:
        return {"error": "Proveedor no encontrado"}
    return {"message": "Proveedor eliminado correctamente"}

def get_supplier(supplier_id):
    db = next(get_db())
    repo = SupplierRepository(db)
    supplier = repo.get_supplier(supplier_id)
    if not supplier:
        return {"error": "Supplier no encontrado"}
    return serialize_supplier(supplier)

def list_suppliers():
    db = next(get_db())
    repo = SupplierRepository(db)
    suppliers = repo.list_suppliers()
    return [serialize_supplier(s) for s in suppliers]

def add_product_to_supplier(supplier_id, product_id):
    db = next(get_db())
    supplier_repo = SupplierRepository(db)
    product_repo = ProductRepository(db)

    supplier = supplier_repo.get_supplier(supplier_id)
    product = product_repo.get_product(product_id)

    if not supplier or not product:
        return {"error": "Supplier o producto no encontrado"}

    supplier_repo.add_product_to_supplier(supplier_id, product)

    # Reconsultar el supplier para asegurar que la relación esté cargada
    supplier = supplier_repo.get_supplier(supplier_id)

    return serialize_supplier(supplier)

def remove_product_from_supplier(supplier_id, product_id):
    db = next(get_db())
    supplier_repo = SupplierRepository(db)
    product_repo = ProductRepository(db)

    supplier = supplier_repo.get_supplier(supplier_id)
    product = product_repo.get_product(product_id)

    if not supplier or not product:
        return {"error": "Proveedor o producto no encontrado"}

    supplier_repo.remove_product_from_supplier(supplier_id, product)
    supplier = supplier_repo.get_supplier(supplier_id)

    return serialize_supplier(supplier)

