from repositories.product.product_repository import ProductRepository
from domain.product.product_entity import ProductEntity
from database.db_manager import get_db, SessionLocal


def create_product(data):
    with SessionLocal() as db:
        repo = ProductRepository(db)
        entity = ProductEntity(
            product_name=data["product_name"],
            format=data.get("format"),
            code=data["code"],
            group_id=data["group_id"]
        )
        product = repo.create_product(entity)
    return {
        "id": product.id,
        "product_name": product.product_name,
        "format": product.format.value,
        "code": product.code,
        "group": {
            "group_code": product.group.group_code,
            "group_description": product.group.group_description,
            "group_name": product.group.group_name,
            "id": product.group.id
        } if product.group else None,
        "suppliers": [
            {
                "id": s.id,
                "supplier_name": s.supplier_name,
                "supplier_email": s.supplier_email,
                "phone_number": s.phone_number
            }
            for s in product.suppliers
        ] if product.suppliers else []
    }

def get_product(product_id):
    with SessionLocal() as db:
        repo = ProductRepository(db)
        product = repo.get_product(product_id)
    if not product:
        return {"error": "Producto no encontrado"}
    return {
        "id": product.id,
        "product_name": product.product_name,
        "format": product.format.value,
        "code": product.code,
        "group": {
            "id": product.group.id,
            "group_name": product.group.group_name
        } if product.group else None,
        "suppliers": [
            {"id": s.id, "supplier_name": s.supplier_name}
            for s in product.suppliers
        ]
    }


def list_products():
    with SessionLocal() as db:
        repo = ProductRepository(db)
        products = repo.list_products()
    return [
        {
            "id": p.id,
            "product_name": p.product_name,
            "format": p.format.value,
            "code": p.code,
            "group": {
                "id": p.group.id,
                "group_name": p.group.group_name
            } if p.group else None,
            "suppliers": [
                {"id": s.id, "supplier_name": s.supplier_name}
                for s in p.suppliers
            ]
        }

        for p in products
    ]

def update_product(product_id, data):
    with SessionLocal() as db:
        repo = ProductRepository(db)
        product = repo.update_product(product_id, data)
    if not product:
        return {"error": "Producto no encontrado"}
    return {
        "id": product.id,
        "product_name": product.product_name,
        "format": product.format.value,
        "code": product.code,
        "group": {
            "group_code": product.group.group_code,
            "group_description": product.group.group_description,
            "group_name": product.group.group_name,
            "id": product.group.id
        } if product.group else None,
        "suppliers": [
            {
                "id": s.id,
                "supplier_name": s.supplier_name,
                "supplier_email": s.supplier_email,
                "phone_number": s.phone_number
            }
            for s in product.suppliers
        ] if product.suppliers else []
    }


def delete_product(product_id):
    with SessionLocal() as db:
        repo = ProductRepository(db)
        product = repo.delete_product(product_id)
    if not product:
        return {"error": "Producto no encontrado"}
    return {"message": f"Producto {product_id} eliminado correctamente"}
