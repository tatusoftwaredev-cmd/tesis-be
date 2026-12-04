class StockEntity:
    def __init__(self, product_id: int, stock_date, bundle_amount: float = 0.0,
                 bundle_size: float = 0.0, bundle_unit: float = 0.0,
                 kilo_amount: float = 0.0, unit_amount: float = 0.0, id: int = None):
        self.id = id
        self.product_id = product_id
        self.stock_date = stock_date
        self.bundle_amount = bundle_amount
        self.bundle_size = bundle_size
        self.bundle_unit = bundle_unit
        self.kilo_amount = kilo_amount
        self.unit_amount = unit_amount
