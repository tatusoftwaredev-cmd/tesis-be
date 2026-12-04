from repositories.group.group_repository import GroupRepository
from domain.group.group_entity import GroupEntity
from database.db_manager import get_db, SessionLocal


def create_group(data):
    with SessionLocal() as db:
        repo = GroupRepository(db)
        entity = GroupEntity(group_name=data["group_name"], group_description=data.get("group_description"), group_code=data["group_code"], max_coverage_days = float(data.get("max_coverage_days", 5.0)))
        group = repo.create_group(entity)
    return {
        "id": group.id,
        "group_code": group.group_code,
        "group_name": group.group_name,
        "group_description": group.group_description,
        "max_coverage_days": group.max_coverage_days
    }

def get_group(group_id):
    with SessionLocal() as db:
        repo = GroupRepository(db)
        group = repo.get_group(group_id)
    if not group:
        return {"error": "Grupo no encontrado"}
    return {
        "id": group.id,
        "group_code": group.group_code,
        "group_name": group.group_name,
        "group_description": group.group_description,
        "max_coverage_days": group.max_coverage_days,
        "products": [
            {"id": p.id, "product_name": p.product_name, "format": p.format.value, "code": p.code}
            for p in group.products
        ]
    }

def list_groups():
    with SessionLocal() as db:
        repo = GroupRepository(db)
        groups = repo.list_groups()
    return [
        {
            "id": g.id,
            "group_code": g.group_code,
            "group_name": g.group_name,
            "group_description": g.group_description,
            "max_coverage_days": g.max_coverage_days
        }
        for g in groups
    ]

def update_group(group_id, data):
    with SessionLocal() as db:
        repo = GroupRepository(db)

        if "max_coverage_days" in data and data["max_coverage_days"] is not None:
            data["max_coverage_days"] = float(data["max_coverage_days"])

        group = repo.update_group(group_id, data)
    if not group:
        return {"error": "Grupo no encontrado"}
    return {
        "id": group.id,
        "group_code": group.group_code,
        "group_name": group.group_name,
        "group_description": group.group_description,
        "max_coverage_days": group.max_coverage_days
    }

def delete_group(group_id):
    with SessionLocal() as db:
        repo = GroupRepository(db)
        group = repo.delete_group(group_id)
    if not group:
        return {"error": "Grupo no encontrado"}
    return {"message": f"Grupo {group_id} eliminado correctamente"}
