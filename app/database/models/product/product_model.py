from sqlalchemy import Column, Integer, String, ForeignKey, Enum
from sqlalchemy.orm import relationship
from database.db_manager import Base
import enum

from database.models.supplier_product.supplier_product import supplier_product


class ProductFormat(enum.Enum):
    UNITS = "UNITS"
    KILOS = "KILOS"
    BUNDLE_KILOS = "BUNDLE_KILOS"
    BUNDLE_UNITS = "BUNDLE_UNITS"

class ProductModel(Base):
    __tablename__ = "product"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    product_name = Column(String, nullable=False)
    format = Column(Enum(ProductFormat), nullable=False)  # Enum en lugar de string
    code = Column(String, unique=True, nullable=False)

    group_id = Column(Integer, ForeignKey("group.id"), nullable=False)
    group = relationship("GroupModel", back_populates="products")

    # Relación inversa con supliers
    suppliers = relationship(
        "SupplierModel",
        secondary=supplier_product,
        back_populates="products"
    )
    stocks = relationship("StockModel", back_populates="product")
    orders = relationship("OrderModel", back_populates="product")
