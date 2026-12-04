class ProductEntity:
    def __init__(self, product_name: str, format: str, code: str, group_id: int, id: int = None, ):
        self.id = id
        self.product_name = product_name
        self.format = format
        self.code = code
        self.group_id = group_id
