class OrderEntity:
    def __init__(self, supplier_id: int, product_id: int, order_date,
                 bundle_amount: float = None, bundle_size: float = None,
                 bundle_unit: float = None, kilo_amount: float = None,
                 unit_amount: float = None, id: int = None):
        self.id = id
        self.supplier_id = supplier_id
        self.product_id = product_id
        self.order_date = order_date
        self.bundle_amount = bundle_amount
        self.bundle_size = bundle_size
        self.bundle_unit = bundle_unit
        self.kilo_amount = kilo_amount
        self.unit_amount = unit_amount
