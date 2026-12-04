from sqlalchemy import Table, Column, Integer, ForeignKey
from database.db_manager import Base

supplier_product = Table(
    "supplier_product",
    Base.metadata,
    Column("supplier_id", Integer, ForeignKey("supplier.id"), primary_key=True),
    Column("product_id", Integer, ForeignKey("product.id"), primary_key=True)
)
