from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from database.db_manager import Base
from database.models.supplier_product.supplier_product import supplier_product

class SupplierModel(Base):
    __tablename__ = "supplier"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    supplier_name = Column(String, nullable=False)
    supplier_email = Column(String, nullable=False, unique=True)
    phone_number = Column(String, nullable=True)

    # Relación muchos a muchos con productos
    products = relationship(
        "ProductModel",
        secondary=supplier_product,
        back_populates="suppliers"
    )
    orders = relationship("OrderModel", back_populates="supplier")