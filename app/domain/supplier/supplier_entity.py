class SupplierEntity:
    def __init__(self, supplier_name: str, supplier_email: str, phone_number: str = None, id: int = None):
        self.id = id
        self.supplier_name = supplier_name
        self.supplier_email = supplier_email
        self.phone_number = phone_number
