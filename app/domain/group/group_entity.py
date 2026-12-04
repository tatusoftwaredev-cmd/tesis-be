class GroupEntity:
    def __init__(self, group_name: str, group_code: str, group_description: str = None, id: int = None, max_coverage_days: float = None):
        self.id = id
        self.group_code = group_code
        self.group_name = group_name
        self.group_description = group_description
        self.max_coverage_days = max_coverage_days