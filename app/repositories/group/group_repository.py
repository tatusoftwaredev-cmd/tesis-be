from database.models.group.group_model import GroupModel
from domain.group.group_entity import GroupEntity

class GroupRepository:
    def __init__(self, db):
        self.db = db
        self.model = GroupModel

    def create_group(self, entity: GroupEntity):
        group = GroupModel(
            group_name=entity.group_name,
            group_description=entity.group_description,
            group_code=entity.group_code,
            max_coverage_days=entity.max_coverage_days if entity.max_coverage_days is not None else 5.0)
        self.db.add(group)
        self.db.commit()
        self.db.refresh(group)
        return group

    def get_group(self, group_id: int):
        return self.db.query(GroupModel).filter_by(id=group_id).first()

    def list_groups(self):
        return self.db.query(GroupModel).all()

    def update_group(self, group_id: int, data: dict):
        group = self.get_group(group_id)
        if not group:
            return None
        for key, value in data.items():
            if hasattr(group, key) and value is not None:
                setattr(group, key, value)
        self.db.commit()
        self.db.refresh(group)
        return group

    def delete_group(self, group_id: int):
        group = self.get_group(group_id)
        if not group:
            return None
        self.db.delete(group)
        self.db.commit()
        return group
